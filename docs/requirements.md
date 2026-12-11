### Quality requirements

| ID | Quality attribute | Requirement | Rationale | Implementation note |
| :---- | :---- | :---- | :---- | :---- |
| QR-01 | Portability | The TRE solution **should** be deployable across different underlying infrastructure platforms with minimal platform-specific changes. | The solution is intended for use across national research infrastructure. | Kubernetes on OpenStack is one example of a portable solution. |
| QR-02 | Interoperability | The TRE solution **must** support the use of cohorts defined in Gen3 data commons. | BioCommons has invested in Gen3 data commons projects and needs the data available there to be usable in a TRE context. | Possible approaches include using a standard interface such as DRS to access the data associated with a cohort, or integrating with Gen3 through a FeF custom app. |

### Design and implementation constraints

| ID | Constraint | Requirement | Rationale | Implementation note |
| :---- | :---- | :---- | :---- | :---- |
| DC-01 | Standards alignment | The project **must** use SATRE and the proposed omics-specific amendments developed by the GUARDIANS TRE WG as design references. | The design needs to reflect both international TRE standards generally, and specifically the needs of omics research in Australia. |  |
| DC-02 | Infrastructure abstraction | Where components (adopted or developed) support only one cloud or HPC platform, the solution **must** isolate the platform-specific functionality behind an interface that allows support for another platform to be added. | This preserves a path to a second platform even if only one backend is implemented during the project. |  |
| DC-03 | Reuse | The project **must** base the solution on existing TRE software where possible. | The 18-month timeframe and available funding very strongly favour adapting existing software. |  |
| DC-04 | Open source | The project **should** use open-source TRE software and release the TRE software it develops under an open-source licence. | Others need to be able to re-fund the project, and maintain and extend the software when the current funding and project arrangements end. Single-vendor relationships make this harder. |  |
