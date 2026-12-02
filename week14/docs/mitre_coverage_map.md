# PayRah SOC — MITRE ATT&CK Coverage Map

| Tactic | Technique ID | Technique Name | Detection Source |
| :--- | :--- | :--- | :--- |
| **Initial Access** | `T1566` | Phishing (English & UrduLish BEC) | Phishing Email + URL Classifier + SPF/DKIM |
| **Discovery** | `T1046` | Network Service Discovery | Supervised IDS (`PortScan`) + PyTorch Autoencoder |
| **Discovery** | `T1087` | Account / Schema Discovery | Postgres `permission denied` + DeepLog LSTM |
| **Credential Access** | `T1110` | Brute Force | Drain3 `ssh_failed` + UEBA Failure Streak |
| **Credential Access / PrivEsc** | `T1078` | Valid Accounts | UEBA Impossible Travel & Off-Hours Baseline |
| **Privilege Escalation** | `T1548` | Abuse Elevation Control (`sudo`) | Regex `sudo_exec` + Sigma + DeepLog |
| **Persistence** | `T1136` | Create Account (`useradd`) | Syslog Correlation Graph (`S2_SSH_to_NewAdmin`) |
| **Exfiltration** | `T1041` | Exfiltration Over C2 Channel | `bytes_ratio` + Autoencoder + Outbound Flow IDS |
| **Impact** | `T1498` | Network Denial of Service | High `packets_per_sec` + `syn_flag_cnt` IDS |
