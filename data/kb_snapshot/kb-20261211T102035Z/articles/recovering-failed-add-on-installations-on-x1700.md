## Issue

Add-On cards can be installed on X1700 Sockets to expand the number of interfaces or install fiber links to the device. If the installation process isn't strictly followed as explained in the [X1700 Socket Deployment Guide](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/Socket_X1700_Deployment_Guide%20(1).pdf?sv=2026-02-06&spr=https&st=2026-12-11T10%3A52%3A39Z&se=2026-12-11T11%3A03%3A39Z&sr=b&sp=r&sig=zEyQSglPRw6s%2Fh4CmOTQ%2BOXkwsSQ6PuQ4btqte00krc%3D), the device may present the following symptoms:

* Add-On interfaces don't show in the Socket WebUI.
* The number of interfaces in the WebUI does not correspond with the installed Add-On card.
* The physical connections do not correspond with the logical interfaces in the WebUI.

**Note:** You can only install one network card add-on in the X1700 Socket at one time, multiple network cards are NOT supported.

## Environment

* X1700 or X1700B devices with failed installed add-on cards.

## Solution

To recover failed add-on card installations, the Socket must be re-installed following the steps below:

* Unassign the Socket from the site in CMA. See [Managing Sockets](/v1/docs/managing-sockets).
* Power off the Socket and remove the Add-On Card.
* Power on the Socket and perform a Factory Reset using a USB drive as explained in [How to Reset an X1700 Socket](/v1/docs/how-to-reset-an-x1700-socket-usb-drive)
* Perform an initial boot of the Socket with the WAN cable plugged in.
* The Socket will be upgraded to the latest version. Re-assign the Socket to the Site.
* Power off the Socket and install the Add-On Card as explained in the [X1700 Socket Deployment Guide](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/Socket_X1700_Deployment_Guide%20(2).pdf?sv=2026-02-06&spr=https&st=2026-12-11T10%3A52%3A39Z&se=2026-12-11T11%3A03%3A39Z&sr=b&sp=r&sig=JYcYyZ7MrGLmpUqxZ69hhfIlReCfzRs4yVkga1ZHb1E%3D).
* Power on the Socket and configure the Add-On in CMA.