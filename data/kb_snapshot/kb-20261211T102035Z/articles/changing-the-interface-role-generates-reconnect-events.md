## Question

I modified the interface role for a Socket WAN port (for example from **Cato** to **disabled**), and then in **Event**, I see reconnect events for all the WAN ports. Why do I see events for ports that I didn't make any changes to?

## Answer

By design, when you change the interface role for a WAN port, all the Socket ports reconnect to the Cato Cloud and the Socket generates an event each time the port reconnects.