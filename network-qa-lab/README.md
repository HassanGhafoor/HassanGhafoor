# Network QA | Ethernet capture validation
Run from this folder using Python 3. No packages, network access or device required.

    python capture.py
    python -m unittest -v

Imagine a network tap should copy four tagged frames once each. Both files contain four records. In fault.pcap a second copy of frame 2 hides the absence of frame 3. A count-only test would pass. The audit compares frame IDs and checks VLAN 42. Reordering is allowed.

Open the included captures in Wireshark if installed. Expand 802.1Q and inspect the first four payload bytes at offset 18. These are custom sequence IDs in big-endian order, not a standard Ethernet field. The low 12 bits of the tag control field hold the VLAN ID.

Try changing the fault list in capture.py to [1,3,4,5]. Predict the missing and unexpected IDs, then run the script again. Change the default VLAN to 99 and explain the failing baseline test. Restore 42.

Scope: synthetic classic little-endian PCAP, single VLAN tag, experimental EtherType, no FCS. This fixture checks the observed output. It cannot prove whether a real loss occurred in the device, link or recorder. No hardware or live traffic was tested.
