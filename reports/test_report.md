# ECU Test Report

| Test | Service | Success | Response |
|------|---------|---------|----------|
| UDS_SessionControl | DiagnosticSessionControl | ✅ | DiagnosticSessionControl response: 5001003201f40000 |
| UDS_ECUReset | ECUReset | ✅ | ECUReset response: 5101 |
| UDS_SecurityAccess | SecurityAccess | ✅ | SecurityAccess response: 67011234 |
| UDS_CommunicationControl | CommunicationControl | ✅ | CommunicationControl response: 6800 |
| UDS_TesterPresent | TesterPresent | ✅ | TesterPresent response: 7e00 |
| UDS_ReadDataByIdentifier | ReadDataByIdentifier | ✅ | ReadDataByIdentifier response: 62f19056494e31323334 |
| UDS_ReadMemoryByAddress | ReadMemoryByAddress | ✅ | ReadMemoryByAddress response: 63deadbeef |
| UDS_ClearDiagnosticInformation | ClearDiagnosticInformation | ✅ | ClearDiagnosticInformation response: 54 |
| UDS_ReadDTCInformation | ReadDTCInformation | ✅ | ReadDTCInformation response: 59020000 |
| UDS_InputOutputControlByIdentifier | InputOutputControlByIdentifier | ✅ | InputOutputControlByIdentifier response: 6ff190 |
| UDS_RoutineControl | RoutineControl | ✅ | RoutineControl response: 7101ff00 |
| test_uds_service[DiagnosticSessionControl-params0-80] | tests.test_uds_expanded | ✅ |  |
| test_uds_service[ECUReset-params1-81] | tests.test_uds_expanded | ✅ |  |
| test_uds_service[SecurityAccess-params2-103] | tests.test_uds_expanded | ✅ |  |
| test_uds_service[TesterPresent-params3-126] | tests.test_uds_expanded | ✅ |  |
| test_uds_service[ReadDataByIdentifier-params4-98] | tests.test_uds_expanded | ✅ |  |
| test_uds_service[ReadMemoryByAddress-params5-99] | tests.test_uds_expanded | ✅ |  |
| test_uds_service[ClearDiagnosticInformation-params6-84] | tests.test_uds_expanded | ✅ |  |
| test_uds_service[ReadDTCInformation-params7-89] | tests.test_uds_expanded | ✅ |  |
| test_uds_service[InputOutputControlByIdentifier-params8-111] | tests.test_uds_expanded | ✅ |  |
| test_uds_service[RoutineControl-params9-113] | tests.test_uds_expanded | ✅ |  |
| test_uds_service[CommunicationControl-params10-104] | tests.test_uds_expanded | ✅ |  |