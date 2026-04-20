
Pool Noodle Water Blaster LAN Game (Fixed)
=========================================

Files:
- server.py  -> run this on one device on the Wi-Fi
- index.html -> served automatically by server.py

How to run:
1. On the host device, open a terminal in this folder.
2. Run: python server.py
3. On the host, open: http://localhost:8000
4. Find the host's local IP address:
   - Windows: ipconfig
   - Mac/Linux: ifconfig or ip addr
5. On every other device on the same Wi-Fi, open:
   http://HOST_IP:8000

Fixes in this build:
- The pool noodle is clearly drawn in the player's hands.
- The blaster now visibly shoots water out of the nozzle.
- The water stream travels to the splash point on a wall or another player.
