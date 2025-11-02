/*
 * Network Monitoring Simulation - NS3
 * 
 * This simulation creates a network topology with 6 nodes:
 * - 3 Client nodes (n0, n1, n2)
 * - 2 Router nodes (n3, n4)
 * - 1 Server node (n5)
 * 
 * Topology:
 *    n0 \          / n5 (Server)
 *    n1 - n3 - n4 
 *    n2 /          
 * 
 * Measures: Throughput, Delay, Packet Loss, Jitter
 */

#include "ns3/core-module.h"
#include "ns3/network-module.h"
#include "ns3/internet-module.h"
#include "ns3/point-to-point-module.h"
#include "ns3/applications-module.h"
#include "ns3/flow-monitor-module.h"
#include "ns3/ipv4-global-routing-helper.h"

using namespace ns3;

NS_LOG_COMPONENT_DEFINE("NetworkMonitoringSimulation");

int main(int argc, char *argv[])
{
    // Simulation parameters
    double simulationTime = 120.0; // seconds - increased from 20 to 120
    uint32_t packetSize = 1024;   // bytes
    std::string dataRate = "10Mbps";
    
    // Allow command line arguments
    CommandLine cmd;
    cmd.AddValue("simulationTime", "Simulation time in seconds", simulationTime);
    cmd.AddValue("dataRate", "Data rate for applications", dataRate);
    cmd.Parse(argc, argv);

    // Enable logging
    LogComponentEnable("NetworkMonitoringSimulation", LOG_LEVEL_INFO);
    
    NS_LOG_INFO("Creating Network Topology...");

    // Create 6 nodes
    NodeContainer allNodes;
    allNodes.Create(6);
    
    // Assign node roles
    NodeContainer clients;
    clients.Add(allNodes.Get(0));
    clients.Add(allNodes.Get(1));
    clients.Add(allNodes.Get(2));
    
    NodeContainer routers;
    routers.Add(allNodes.Get(3));
    routers.Add(allNodes.Get(4));
    
    Ptr<Node> server = allNodes.Get(5);

    // Create point-to-point links
    PointToPointHelper p2pClientRouter;
    p2pClientRouter.SetDeviceAttribute("DataRate", StringValue("10Mbps"));
    p2pClientRouter.SetChannelAttribute("Delay", StringValue("5ms"));
    
    PointToPointHelper p2pRouterRouter;
    p2pRouterRouter.SetDeviceAttribute("DataRate", StringValue("100Mbps"));
    p2pRouterRouter.SetChannelAttribute("Delay", StringValue("2ms"));
    
    PointToPointHelper p2pRouterServer;
    p2pRouterServer.SetDeviceAttribute("DataRate", StringValue("50Mbps"));
    p2pRouterServer.SetChannelAttribute("Delay", StringValue("3ms"));

    // Install devices and channels
    NetDeviceContainer devices;
    
    // Client 0 to Router 3
    NetDeviceContainer d0 = p2pClientRouter.Install(clients.Get(0), routers.Get(0));
    devices.Add(d0);
    
    // Client 1 to Router 3
    NetDeviceContainer d1 = p2pClientRouter.Install(clients.Get(1), routers.Get(0));
    devices.Add(d1);
    
    // Client 2 to Router 3
    NetDeviceContainer d2 = p2pClientRouter.Install(clients.Get(2), routers.Get(0));
    devices.Add(d2);
    
    // Router 3 to Router 4
    NetDeviceContainer d3 = p2pRouterRouter.Install(routers.Get(0), routers.Get(1));
    devices.Add(d3);
    
    // Router 4 to Server
    NetDeviceContainer d4 = p2pRouterServer.Install(routers.Get(1), server);
    devices.Add(d4);

    // Install Internet stack
    InternetStackHelper internet;
    internet.Install(allNodes);

    // Assign IP addresses
    Ipv4AddressHelper ipv4;
    
    ipv4.SetBase("10.1.1.0", "255.255.255.0");
    Ipv4InterfaceContainer i0 = ipv4.Assign(d0);
    
    ipv4.SetBase("10.1.2.0", "255.255.255.0");
    Ipv4InterfaceContainer i1 = ipv4.Assign(d1);
    
    ipv4.SetBase("10.1.3.0", "255.255.255.0");
    Ipv4InterfaceContainer i2 = ipv4.Assign(d2);
    
    ipv4.SetBase("10.1.4.0", "255.255.255.0");
    Ipv4InterfaceContainer i3 = ipv4.Assign(d3);
    
    ipv4.SetBase("10.1.5.0", "255.255.255.0");
    Ipv4InterfaceContainer i4 = ipv4.Assign(d4);

    // Enable global routing
    Ipv4GlobalRoutingHelper::PopulateRoutingTables();

    NS_LOG_INFO("Setting up Applications...");

    // Server address
    Address serverAddress(InetSocketAddress(i4.GetAddress(1), 9));

    // Create UDP Echo Server on server node
    UdpEchoServerHelper echoServer(9);
    ApplicationContainer serverApps = echoServer.Install(server);
    serverApps.Start(Seconds(1.0));
    serverApps.Stop(Seconds(simulationTime));

    // Create UDP Echo Clients from client nodes
    UdpEchoClientHelper echoClient1(i4.GetAddress(1), 9);
    echoClient1.SetAttribute("MaxPackets", UintegerValue(1000));
    echoClient1.SetAttribute("Interval", TimeValue(Seconds(0.01)));
    echoClient1.SetAttribute("PacketSize", UintegerValue(packetSize));
    
    ApplicationContainer clientApps1 = echoClient1.Install(clients.Get(0));
    clientApps1.Start(Seconds(2.0));
    clientApps1.Stop(Seconds(simulationTime));

    UdpEchoClientHelper echoClient2(i4.GetAddress(1), 9);
    echoClient2.SetAttribute("MaxPackets", UintegerValue(800));
    echoClient2.SetAttribute("Interval", TimeValue(Seconds(0.015)));
    echoClient2.SetAttribute("PacketSize", UintegerValue(packetSize));
    
    ApplicationContainer clientApps2 = echoClient2.Install(clients.Get(1));
    clientApps2.Start(Seconds(3.0));
    clientApps2.Stop(Seconds(simulationTime));

    // TCP Bulk Send Application from Client 2
    uint16_t port = 50000;
    Address sinkAddress(InetSocketAddress(i4.GetAddress(1), port));
    
    PacketSinkHelper sinkHelper("ns3::TcpSocketFactory", InetSocketAddress(Ipv4Address::GetAny(), port));
    ApplicationContainer sinkApp = sinkHelper.Install(server);
    sinkApp.Start(Seconds(1.0));
    sinkApp.Stop(Seconds(simulationTime));

    BulkSendHelper bulkSend("ns3::TcpSocketFactory", sinkAddress);
    bulkSend.SetAttribute("MaxBytes", UintegerValue(0)); // Unlimited
    bulkSend.SetAttribute("SendSize", UintegerValue(packetSize));
    
    ApplicationContainer bulkSendApp = bulkSend.Install(clients.Get(2));
    bulkSendApp.Start(Seconds(2.5));
    bulkSendApp.Stop(Seconds(simulationTime - 1));

    NS_LOG_INFO("Setting up Flow Monitor...");

    // Install Flow Monitor
    FlowMonitorHelper flowmon;
    Ptr<FlowMonitor> monitor = flowmon.InstallAll();

    // Enable pcap tracing
    p2pClientRouter.EnablePcapAll("network-monitor");
    
    // Enable ASCII tracing
    AsciiTraceHelper ascii;
    p2pClientRouter.EnableAsciiAll(ascii.CreateFileStream("network-monitor.tr"));

    NS_LOG_INFO("Starting Simulation...");
    
    // Run simulation
    Simulator::Stop(Seconds(simulationTime));
    Simulator::Run();

    NS_LOG_INFO("Collecting Statistics...");

    // Print Flow Monitor statistics
    monitor->CheckForLostPackets();
    Ptr<Ipv4FlowClassifier> classifier = DynamicCast<Ipv4FlowClassifier>(flowmon.GetClassifier());
    FlowMonitor::FlowStatsContainer stats = monitor->GetFlowStats();

    std::cout << "\n=== Flow Monitor Statistics ===\n";
    for (std::map<FlowId, FlowMonitor::FlowStats>::const_iterator i = stats.begin(); i != stats.end(); ++i)
    {
        Ipv4FlowClassifier::FiveTuple t = classifier->FindFlow(i->first);
        
        std::cout << "\nFlow " << i->first << " (" << t.sourceAddress << " -> " << t.destinationAddress << ")\n";
        std::cout << "  Tx Packets: " << i->second.txPackets << "\n";
        std::cout << "  Rx Packets: " << i->second.rxPackets << "\n";
        std::cout << "  Tx Bytes: " << i->second.txBytes << "\n";
        std::cout << "  Rx Bytes: " << i->second.rxBytes << "\n";
        std::cout << "  Throughput: " << i->second.rxBytes * 8.0 / (simulationTime - 2.0) / 1024 / 1024 << " Mbps\n";
        std::cout << "  Mean Delay: " << i->second.delaySum.GetSeconds() / i->second.rxPackets << " s\n";
        std::cout << "  Mean Jitter: " << i->second.jitterSum.GetSeconds() / (i->second.rxPackets - 1) << " s\n";
        
        double lossRatio = 0.0;
        if (i->second.txPackets > 0)
        {
            lossRatio = ((i->second.txPackets - i->second.rxPackets) * 100.0) / i->second.txPackets;
        }
        std::cout << "  Packet Loss: " << lossRatio << " %\n";
    }

    // Save Flow Monitor statistics to XML file
    monitor->SerializeToXmlFile("network-monitor-flowmon.xml", true, true);

    std::cout << "\n=== Simulation Complete ===\n";
    std::cout << "Output files generated:\n";
    std::cout << "  - network-monitor-flowmon.xml (Flow statistics)\n";
    std::cout << "  - network-monitor.tr (ASCII trace)\n";
    std::cout << "  - network-monitor-*.pcap (Packet captures)\n\n";

    Simulator::Destroy();
    return 0;
}
