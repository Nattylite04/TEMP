"""Builds FourMachineDemoGuide.pdf.

Run from the project folder: uv run --with reportlab python docs/make_guide.py
"""
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (PageBreak, Paragraph, Preformatted,
                                SimpleDocTemplate, Spacer, Table, TableStyle)

BLUE = colors.HexColor("#1f5fae")
GREY = colors.HexColor("#f2f4f7")
LINE = colors.HexColor("#c3c8cf")
WIDTH = letter[0] - 1.7 * inch

body = ParagraphStyle("body", fontName="Helvetica", fontSize=10, leading=14, spaceAfter=6)
cell = ParagraphStyle("cell", parent=body, fontSize=9, leading=12, spaceAfter=0)
head = ParagraphStyle("head", parent=cell, fontName="Helvetica-Bold")
title = ParagraphStyle("title", parent=body, fontName="Helvetica-Bold", fontSize=22, leading=27)
h1 = ParagraphStyle("h1", parent=body, fontName="Helvetica-Bold", fontSize=14, leading=18,
                    textColor=BLUE, spaceBefore=10, spaceAfter=5, keepWithNext=1)
h2 = ParagraphStyle("h2", parent=body, fontName="Helvetica-Bold", fontSize=10.5,
                    spaceBefore=5, spaceAfter=3, keepWithNext=1)
code = ParagraphStyle("code", fontName="Courier", fontSize=8.4, leading=11.5)

story = []


def add(*items):
    story.extend(items)


def p(text):
    add(Paragraph(text, body))


def H1(text):
    add(Paragraph(text, h1))


def H2(text):
    add(Paragraph(text, h2))


def c(text):
    return f'<font face="Courier" size="8.4">{text}</font>'


def box(flowable, fill, border):
    t = Table([[flowable]], colWidths=[WIDTH])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), fill),
                           ("BOX", (0, 0), (-1, -1), 0.5, border),
                           ("LEFTPADDING", (0, 0), (-1, -1), 8),
                           ("TOPPADDING", (0, 0), (-1, -1), 5),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    add(t, Spacer(1, 7))


def block(text):
    box(Preformatted(text.strip("\n"), code), GREY, LINE)


def note(text):
    box(Paragraph(text, cell), colors.HexColor("#fdf3d8"), colors.HexColor("#dba520"))


def table(rows, widths):
    data = [[Paragraph(x, head if i == 0 else cell) for x in row] for i, row in enumerate(rows)]
    t = Table(data, colWidths=[w * WIDTH for w in widths], repeatRows=1)
    t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.5, LINE),
                           ("BACKGROUND", (0, 0), (-1, 0), GREY),
                           ("VALIGN", (0, 0), (-1, -1), "TOP"),
                           ("TOPPADDING", (0, 0), (-1, -1), 4),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
    add(t, Spacer(1, 8))


add(Paragraph("Four-Machine Demo Guide", title))
p("CS4390 P2P file sharing project: one tracker and three peers, each on its own machine, "
  "with commands typed live.")
table([
    ["Machine", "Role", "Starts with", "Command (tracker first)"],
    ["1", "Tracker, port 3490", "no files", c("bash run_live_demo.sh tracker")],
    ["2", "Peer1, port 5001", "notes_small.txt (50 KB)", c("bash run_live_demo.sh peer 1 &lt;T_IP&gt;")],
    ["3", "Peer2, port 5002", "video_large.bin (4.5 MB)", c("bash run_live_demo.sh peer 2 &lt;T_IP&gt;")],
    ["4", "Peer3, port 5003", "photo_medium.bin (1 MB)", c("bash run_live_demo.sh peer 3 &lt;T_IP&gt;")],
], [.11, .2, .26, .43])
p("<b>&lt;T_IP&gt;</b> is the tracker machine's network address (step 2.3). Type the same value on "
  "every peer machine. Each peer has one file to share and two it can download.")
note("<b>Use four separate machines.</b> Several peers on one machine do not count, so do not use "
     + c("make demo") + " in class. It is a scripted 13-peer test for one or two machines.")

H1("1. Before demo day: install and build (all four machines)")
p("Each machine needs Ubuntu, or Ubuntu in WSL on Windows. In an Ubuntu terminal:")
block("""
sudo apt update
sudo apt install -y build-essential libssl-dev netcat-openbsd git
cd ~
git clone https://github.com/Nattylite04/TEMP.git ProjectComplete
cd ProjectComplete
make
make test        # must end with: ALL LOCAL DEMO CHECKS PASSED
""")
p("If the folder is already there, run " + c("git pull") + " and " + c("make") + " in it instead. "
  "All four machines must have the same version.")

H1("2. Before demo day: open each machine to the network (all four)")
p("Every peer also uploads to the others, so all four machines must accept incoming connections, "
  "not only the tracker. On Ubuntu without Windows, skip to 2.3; if its firewall is on, run "
  + c("sudo ufw allow 3490,5001:5003/tcp") + ".")
H2("2.1 Turn on mirrored networking (Windows 11, 22H2 or newer)")
p("In Notepad, save this as " + c("C:\\Users\\&lt;you&gt;\\.wslconfig") + ". Choose \"All files\" so it is "
  "not saved as .txt. For Windows 10, see section 6.")
block("""
[wsl2]
networkingMode=mirrored
""")
H2("2.2 Restart WSL and open the ports (PowerShell as Administrator)")
block("""
wsl --shutdown
New-NetFirewallRule -DisplayName "CS4390 P2P" -Direction Inbound -Protocol TCP `
    -LocalPort 3490,5001-5013 -Action Allow
Set-NetFirewallHyperVVMSetting -Name '{40E0AC32-46A5-438A-A0B2-2B479E8F2E90}' `
    -DefaultInboundAction Allow
""")
H2("2.3 Join the same network and find the address")
p("CometNet may block connections between machines. A phone hotspot with all four machines joined "
  "is the simplest choice; check that the phone allows four devices. Then, in Ubuntu:")
block("hostname -I")
p("The address must match the Wi-Fi IPv4 address that " + c("ipconfig") + " shows in Windows. If it does "
  "not match, mirrored mode is off: check the file name in 2.1 and run " + c("wsl --shutdown") + " again. "
  "An iPhone hotspot gives addresses like 172.20.10.3, which are fine.")
p("The tracker machine's address is <b>&lt;T_IP&gt;</b>. It can change each time you join a network, "
  "so look it up again on demo day.")

H1("3. Start and check")
p("Do this for every practice run, and again in class before your turn.")
table([
    ["Step", "Where", "What to do"],
    ["1", "Machine 1", c("bash run_live_demo.sh tracker") + "<br/>Wait for \"listening on port 3490\"."],
    ["2", "Machines 2, 3, 4", c("bash run_live_demo.sh peer N &lt;T_IP&gt;") + " with N = 1, 2, 3.<br/>"
     "Wait for \"createtracker succ\" and \"PeerN: started\"."],
    ["3", "Machines 2, 3, 4", "In a second terminal, in the project folder:<br/>"
     + c("bash run_live_demo.sh check &lt;T_IP&gt;") + "<br/>All three must end with READY."],
], [.08, .2, .72])
block("""
ok    tracker  172.20.10.3:3490
ok    Peer1    172.20.10.4:5001
ok    Peer2    172.20.10.5:5002
ok    Peer3    172.20.10.6:5003
READY: this machine reaches the tracker and all three peers
""")
p("Each peer prints the commands it can run, with its own address filled in, so you can copy them "
  "during the demo.")
note("<b>These start commands reset the demo.</b> They delete old tracker files and old downloads of the "
     "three demo files. After practicing, stop everything (Ctrl-C) and repeat steps 1 to 3. "
     "Otherwise GET answers \"already have\" because the file was downloaded earlier.")

add(PageBreak())
H1("4. The five minutes")
p("Arrive with section 3 done and all terminals open. Keep laptops plugged in, with sleep turned off. "
  "Each member first explains their own part, then:")
table([
    ["Where", "Type", "What to point out"],
    ["Peer3", c("REQ LIST"), "The tracker lists three files, one from each peer machine."],
    ["Peer3", c("GET video_large.bin.track"),
     "The tracker file's MD5 is checked, then 4 threads fetch different segments from Peer2's address. "
     "About 15 seconds, ending in \"MD5 match\"."],
    ["Peer1", c("GET video_large.bin.track"),
     "Run it after Peer3 finishes. The segments come from <b>Peer3's</b> address, because the peer with "
     "the newest timestamp is chosen. A downloader has become a source."],
    ["Peer2", c("GET notes_small.txt.track"), "A quick download in the other direction."],
    ["Any peer", c("updatetracker ...") + "<br/>(copy the printed line)",
     "The reply is \"updatetracker FILE succ\", and the tracker window shows the request."],
    ["Tracker", c("peers"),
     "Lists each peer with its address, first connection and last request. New peers are also announced "
     "with \"&gt;&gt;&gt; PeerN CONNECTED\"."],
], [.12, .34, .54])
H2("If the TA picks the command")
table([
    ["Command", "Notes"],
    [c("REQ LIST"), "Lists the tracker's files."],
    [c("GET FILE.track"), "Gets the tracker file, then downloads FILE."],
    [c("updatetracker FILE START END IP PORT"),
     "All lowercase, with all five values. " + c("UPDATE") + " alone is not a command. Use this peer's own "
     "address and only bytes it really has, because other peers will rely on it."],
    [c("share FILE description"),
     "Sends createtracker for a file in this peer's shared folder, with the size and MD5 filled in."],
], [.42, .58])

H1("5. If something goes wrong")
table([
    ["Symptom", "Fix"],
    ["\"cannot reach the tracker\"", "Start the tracker first. Check &lt;T_IP&gt;, that both machines are on the "
     "same network, and step 2.2 on machine 1."],
    ["check: \"PeerN cannot be reached\"", "Is that peer still running? If so, do step 2.2 on <b>that</b> machine. If the "
     "address shown is wrong, restart it with " + c("ADVERTISE_IP=&lt;its IP&gt;") + " in front of the command."],
    ["check: \"not registered\"", "That peer has not started, or the tracker was reset after it did. Start the peer again."],
    ["\"shares address ... with another role\"", "Two roles are on one machine, or a peer advertises the wrong address."],
    ["\"the tracker has a different ...\"", "Two machines used the same peer number, or a laptop was swapped. Fix the "
     "number, or restart the tracker and then all peers."],
    ["\"port ... is in use\"", "An old run is still going: " + c("pkill -x tracker; pkill -x peer")],
    ["A peer closes mid-demo", c("cd peerN &amp;&amp; ./peer") + " restarts it and continues unfinished downloads, with no reset."],
    ["The tracker closes mid-demo", c("./tracker") + " restarts it and keeps its files. The peers can stay open."],
    ["The network changed", "Addresses changed too. Repeat section 3 on all machines."],
], [.34, .66])

H1("6. Windows 10 (no mirrored mode)")
p("Use a Windows 11 machine if you can. Otherwise, skip 2.1 and forward the ports into WSL. "
  "In Ubuntu, " + c("hostname -I") + " shows &lt;WSL_IP&gt;. In PowerShell as Administrator:")
block("""
foreach ($p in 3490,5001,5002,5003) {
  netsh interface portproxy add v4tov4 listenport=$p listenaddress=0.0.0.0 `
    connectport=$p connectaddress=<WSL_IP>
}
New-NetFirewallRule -DisplayName "CS4390 P2P" -Direction Inbound -Protocol TCP `
    -LocalPort 3490,5001-5013 -Action Allow
""")
p("This machine's address is then the Wi-Fi IPv4 address from " + c("ipconfig") + ", and a peer must be told to use it:")
block("ADVERTISE_IP=<Wi-Fi IP> bash run_live_demo.sh peer N <T_IP>")
p("&lt;WSL_IP&gt; can change when WSL restarts. If it does, run " + c("netsh interface portproxy reset")
  + " and add the ports again.")

H1("7. After the demo: undo the Windows changes")
block("""
Remove-NetFirewallRule -DisplayName "CS4390 P2P"
Set-NetFirewallHyperVVMSetting -Name '{40E0AC32-46A5-438A-A0B2-2B479E8F2E90}' `
    -DefaultInboundAction NotConfigured
netsh interface portproxy reset      # only if you used section 6
""")
p("Then delete the lines you added to " + c(".wslconfig") + " and run " + c("wsl --shutdown") + ".")


def footer(canvas, doc):
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.grey)
    canvas.drawString(.85 * inch, .5 * inch, "CS4390 P2P project - Four-Machine Demo Guide")
    canvas.drawRightString(letter[0] - .85 * inch, .5 * inch, f"Page {doc.page}")


SimpleDocTemplate("FourMachineDemoGuide.pdf", pagesize=letter, leftMargin=.85 * inch,
                  rightMargin=.85 * inch, topMargin=.75 * inch, bottomMargin=.8 * inch,
                  title="Four-Machine Demo Guide", author="CS4390 P2P project"
                  ).build(story, onFirstPage=footer, onLaterPages=footer)
