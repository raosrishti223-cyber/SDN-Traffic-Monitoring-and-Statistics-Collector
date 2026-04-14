# SDN Traffic Monitoring and Statistics Collector (POX + Mininet)

## Description
This project implements an SDN-based traffic monitoring system using Mininet and the POX controller. It installs flow rules dynamically, collects flow statistics (packet and byte counts), and demonstrates firewall filtering and QoS using priority-based flows.



##  Features
- Dynamic flow rule installation (match–action)
- Traffic monitoring using Flow Statistics
- Periodic statistics collection
- Firewall / Access Control (blocking specific host)
- Basic QoS using priority-based flow priority
- Network testing using ping and iperf
- Flow table observation before and after traffic



##  Requirements
- Ubuntu / Linux
- Python 3
- Mininet
- POX Controller
- Open vSwitch



##  Installation

### 1. Install Mininet

sudo apt update
sudo apt install mininet

2. Download POX Controller
git clone https://github.com/noxrepo/pox.git
📂 Setup
Place Controller File

Copy file into POX directory:

cp traffic_monitor.py ~/pox/pox/ext/

▶️ Running the Project

Step 1: Start POX Controller
cd ~/pox
python3 pox.py log.level --DEBUG ext.traffic_monitor

Step 2: Start Mininet
sudo mn --topo single,3 --controller remote

🧪 Test Scenarios
🟢 Normal Case
pingall

✔ All hosts reachable (0% loss)

Firewall Case

(Set in code)

BLOCKED_IP = "10.0.0.3"
pingall

✔ Packet loss observed (~66%) due to blocking

Performance Testing
Ping Test
h1 ping -c 5 h2
Throughput Test (iperf)
h1 iperf -s
h2 iperf -c 10.0.0.1
📈 Flow Table

Check flow table:

sudo ovs-ofctl dump-flows s1
Before traffic → empty
After traffic → flow entries installed
Firewall → blocked flows not present

QoS
High priority assigned to specific traffic
Verified in flow table:

Example:

priority=100 → high priority
priority=10  → normal priority

