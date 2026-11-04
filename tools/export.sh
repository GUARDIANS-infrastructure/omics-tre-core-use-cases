#!/usr/bin/env bash
set -euo pipefail

script_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
project_dir=$(dirname -- "$script_dir")
input="$project_dir/use-cases/core-use-cases.md"
output=""
layout=""
layout_selected=false
positionals=()

usage() {
    cat <<'EOF'
Usage: tools/export.sh [INPUT.md [OUTPUT.pdf]] [--layout FILE | --no-layout]

Rebuild referenced PlantUML SVG/PNG files, then export Markdown to PDF.
Defaults: use-cases/core-use-cases.md -> output/pdf/core-use-cases.pdf
Custom inputs default to output/pdf/<input-name>.pdf.
Relative arguments are resolved from your current directory.

Options:
  --layout FILE   Use custom JSON page-layout rules
  --no-layout     Use automatic pagination instead of the core-use-cases layout
  -h, --help      Show this help

Environment overrides:
  PYTHON          Python executable (default: tools/.venv/bin/python, or python3)
  PLANTUML        PlantUML executable (default: plantuml)
  PLANTUML_JAR    Use java -jar with this PlantUML jar instead
  RSVG_CONVERT    SVG converter executable (default: rsvg-convert)
  SOURCE_BASE_URL Repository URL for the Markdown directory (optional)
  REVISION_FILE   Frozen revision JSON (optional; otherwise derived from Git)
EOF
}

die() { printf 'export.sh: %s\n' "$*" >&2; exit 1; }

while (($#)); do
    case "$1" in
        -h|--help) usage; exit 0 ;;
        --layout)
            (($# >= 2)) || die "--layout requires a file"
            layout=$2; layout_selected=true; shift 2 ;;
        --no-layout) layout=""; layout_selected=true; shift ;;
        --) shift; positionals+=("$@"); break ;;
        -*) die "Unknown option: $1" ;;
        *) positionals+=("$1"); shift ;;
    esac
done
((${#positionals[@]} <= 2)) || die "Expected at most an input and an output; see --help"
if ((${#positionals[@]} >= 1)); then input=${positionals[0]}; fi
if ((${#positionals[@]} == 2)); then output=${positionals[1]}; fi
[[ -f "$input" ]] || die "Markdown input does not exist: $input"
input=$(cd -- "$(dirname -- "$input")" && printf '%s/%s' "$PWD" "$(basename -- "$input")")
if [[ -z "$output" ]]; then
    name=$(basename -- "$input")
    output="$project_dir/output/pdf/${name%.*}.pdf"
fi
if ! $layout_selected && [[ "$input" == "$project_dir/use-cases/core-use-cases.md" ]]; then
    layout="$script_dir/core-use-cases.layout.json"
fi
[[ -z "$layout" || -f "$layout" ]] || die "Layout file does not exist: $layout"

python=${PYTHON:-}
if [[ -z "$python" ]]; then
    if [[ -x "$script_dir/.venv/bin/python" ]]; then python="$script_dir/.venv/bin/python"; else python=python3; fi
fi
command -v "$python" >/dev/null || die "Python not found: $python"
"$python" -c 'import markdown, reportlab, pypdf' 2>/dev/null || die "Missing Python dependencies. Install tools/requirements.txt into tools/.venv, or set PYTHON; see tools/README.md."

work_dir=$(mktemp -d "${TMPDIR:-/tmp}/tre-export.XXXXXXXX")
trap 'rm -rf -- "$work_dir"' EXIT
"$python" "$script_dir/export.py" --input "$input" --list-images --null > "$work_dir/images"
revision_file=${REVISION_FILE:-$work_dir/revision.json}
if [[ -z "${REVISION_FILE:-}" ]]; then
    "$python" "$script_dir/revision.py" --input "$input" --output "$revision_file"
fi
args=(--input "$input" --output "$output" --revision-file "$revision_file")
if [[ -n "${SOURCE_BASE_URL:-}" ]]; then args+=(--source-base-url "$SOURCE_BASE_URL"); fi
if [[ -n "$layout" ]]; then args+=(--layout "$layout"); fi

plantuml_command=()
if [[ -n "${PLANTUML_JAR:-}" ]]; then
    [[ -f "$PLANTUML_JAR" ]] || die "PlantUML jar does not exist: $PLANTUML_JAR"
    command -v java >/dev/null || die "Java is required for PLANTUML_JAR"
    jar=$(cd -- "$(dirname -- "$PLANTUML_JAR")" && printf '%s/%s' "$PWD" "$(basename -- "$PLANTUML_JAR")")
    plantuml_command=(java -jar "$jar")
else
    plantuml_command=("${PLANTUML:-plantuml}")
fi

index=0
while IFS= read -r -d '' image; do
    if [[ "${image,,}" != *.svg ]]; then
        [[ -f "$image" ]] || die "Image does not exist: $image"
        continue
    fi
    puml="${image%.*}.puml"
    if [[ -f "$puml" ]]; then
        command -v "${plantuml_command[0]}" >/dev/null || die "PlantUML is required to render $puml"
        printf 'Rendering %s\n' "$puml"
        # Work beside the source so relative PlantUML !include paths still work.
        for format in svg png; do
            (
                cd -- "$(dirname -- "$puml")"
                JAVA_TOOL_OPTIONS="${JAVA_TOOL_OPTIONS:+$JAVA_TOOL_OPTIONS }-Djava.awt.headless=true -XX:-UsePerfData" \
                    "${plantuml_command[@]}" -failfast2 -pipe "-t$format" < "$puml" > "$work_dir/diagram.$format"
            )
        done
        mv -- "$work_dir/diagram.svg" "$image"
        mv -- "$work_dir/diagram.png" "${image%.*}.png"
    fi
    [[ -f "$image" ]] || die "Neither the SVG nor a matching PlantUML source exists: $image"
    converter=${RSVG_CONVERT:-rsvg-convert}
    command -v "$converter" >/dev/null || die "rsvg-convert is required to convert SVG figures"
    figure_pdf="$work_dir/figure-$index.pdf"
    "$converter" --format pdf --output "$figure_pdf" "$image"
    args+=(--figure "$image=$figure_pdf")
    index=$((index + 1))
done < "$work_dir/images"

"$python" "$script_dir/export.py" "${args[@]}"
