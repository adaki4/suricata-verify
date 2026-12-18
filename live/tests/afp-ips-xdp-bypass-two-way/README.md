# AF-PACKET IPS with XDP bypass in both directions

AF_PACKET IPS between `client0` and `server0` with XDP bypass on both
interfaces. A TCP flow is bypassed by a rule, then the client and an echo
server keep exchanging messages for longer than half of the bypassed flow
timeout.

The test checks that both directions of the bypassed flow are forwarded by XDP
in the kernel:

- the capture method counted packets in both directions
  (`flow.bypassed.pkts_toserver` and `flow.bypassed.pkts_toclient`),
- server to client packets stopped reaching Suricata after the bypass,
- the flow ended as bypassed by the capture method, and was not downgraded to
  local bypass by server to client packets still seen by Suricata.

The XDP program of each interface has its own flow table. If the bypass only
installs the flow in the table of the interface the bypassing packet came
from, the other direction is never offloaded and the test fails.
