from pox.core import core
import pox.openflow.libopenflow_01 as of
from pox.lib.recoco import Timer

log = core.getLogger()

#  Firewall Rule (BLOCK specific IP or MAC)
BLOCKED_IP = "10.0.0.3"   # Example: block h3 but can Use None if without firewall
BLOCKED_MAC = None        # Optional: set MAC if needed

#  QoS Rule (prioritize specific traffic)
PRIORITY_IP = "10.0.0.2"  # Example: prioritize traffic to h2


def _handle_ConnectionUp(event):
    log.info("Switch %s connected", event.dpid)


def _handle_PacketIn(event):
    packet = event.parsed
    if not packet:
        return

    in_port = event.port
    src = packet.src
    dst = packet.dst

    ip_packet = packet.find('ipv4')

    log.info("Packet: %s -> %s | port=%s", src, dst, in_port)

    # =========================
    #  FIREWALL (BLOCKING)
    # =========================
    if ip_packet:
        if ip_packet.srcip == BLOCKED_IP or ip_packet.dstip == BLOCKED_IP:
            log.info("Blocked traffic involving %s", BLOCKED_IP)
            return  # Drop packet

    if BLOCKED_MAC:
        if str(src) == BLOCKED_MAC or str(dst) == BLOCKED_MAC:
            log.info(" Blocked MAC %s", BLOCKED_MAC)
            return


    # =========================
    #  QoS / PRIORITY FLOW
    # =========================
    msg = of.ofp_flow_mod()

    msg.match = of.ofp_match.from_packet(packet, in_port)
    msg.idle_timeout = 30
    msg.hard_timeout = 60

    if ip_packet and ip_packet.dstip == PRIORITY_IP:
        msg.priority = 100  # Higher priority
        log.info(" High priority flow for %s", PRIORITY_IP)
    else:
        msg.priority = 10   # Default priority

    # =========================
    #  ROUTING BEHAVIOR
    # =========================
    # Simple routing: instead of always FLOOD, you can customize
    # For demo: still FLOOD but structured for extension

    msg.actions.append(of.ofp_action_output(port=of.OFPP_FLOOD))
    event.connection.send(msg)

    # =========================
    #  FORWARD CURRENT PACKET
    # =========================
    pkt_out = of.ofp_packet_out()
    pkt_out.data = event.ofp
    pkt_out.actions.append(of.ofp_action_output(port=of.OFPP_FLOOD))
    pkt_out.in_port = in_port
    event.connection.send(pkt_out)


def _handle_FlowStatsReceived(event):
    log.info("FlowStatsReceived from %s", event.connection.dpid)
    for stat in event.stats:
        log.info(
            "Flow | in_port=%s src=%s dst=%s | packets=%s bytes=%s | priority=%s",
            stat.match.in_port,
            stat.match.nw_src,
            stat.match.nw_dst,
            stat.packet_count,
            stat.byte_count,
            stat.priority
)


def _request_stats():
    for conn in core.openflow._connections.values():
        conn.send(of.ofp_stats_request(body=of.ofp_flow_stats_request()))


def launch():
    core.openflow.addListenerByName("ConnectionUp", _handle_ConnectionUp)
    core.openflow.addListenerByName("PacketIn", _handle_PacketIn)
    core.openflow.addListenerByName("FlowStatsReceived", _handle_FlowStatsReceived)

    Timer(10, _request_stats, recurring=True)

    log.info(" Traffic Monitor + Firewall + QoS Started")

