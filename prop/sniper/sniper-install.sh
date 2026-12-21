#!/bin/bash
# Installs the PAPER-ONLY meme-coin sniper measurement as a background job on this Mac (separate from the prop bot).
# No wallet, no keys, no orders - public read-only APIs. Runs 24/7 (keeps the Mac awake while plugged in).
# Results:  python3 ~/p100-sniper/sniper_paper.py --summary
# Stop:     launchctl bootout gui/$(id -u)/com.veloikos.p100sniper
set -e
mkdir -p ~/p100-sniper ~/Documents/p100-prop/sniper-data
cp ~/Documents/p100-prop/sniper/sniper_paper.py ~/p100-sniper/
PL=~/Library/LaunchAgents/com.veloikos.p100sniper.plist
cat > "$PL" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>com.veloikos.p100sniper</string>
  <key>ProgramArguments</key><array><string>/usr/bin/caffeinate</string><string>-i</string><string>/usr/bin/python3</string><string>$HOME/p100-sniper/sniper_paper.py</string></array>
  <key>EnvironmentVariables</key><dict><key>SNIPER_DATA</key><string>$HOME/Documents/p100-prop/sniper-data</string></dict>
  <key>RunAtLoad</key><true/>
  <key>KeepAlive</key><true/>
  <key>StandardOutPath</key><string>$HOME/Documents/p100-prop/sniper-data/sniper.log</string>
  <key>StandardErrorPath</key><string>$HOME/Documents/p100-prop/sniper-data/sniper.log</string>
</dict></plist>
PLIST
launchctl bootout gui/$(id -u)/com.veloikos.p100sniper 2>/dev/null || true
launchctl bootstrap gui/$(id -u) "$PL"
sleep 20
tail -3 ~/Documents/p100-prop/sniper-data/sniper.log
echo "PAPER SNIPER RUNNING (no money, no wallet). Summary: SNIPER_DATA=~/Documents/p100-prop/sniper-data python3 ~/p100-sniper/sniper_paper.py --summary"
