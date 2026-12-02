# Troubleshooting

## Tests cannot import `backend`

Run tests from the `smart-room` directory, not its parent.

## A command is rejected

This is fail-safe behavior. Milestone 1 accepts only explicit on/off phrases containing `light` or `lights`. Ambiguous and unsupported requests never reach the device layer.

## One simulated bulb fails

Set `SimulatedLight.reachable = False` in a test to reproduce partial failures. The group result should report one success and one unverified device, never total success.

## Future WiZ discovery fails

Check that the computer and bulbs share a LAN/VLAN, client isolation is disabled, UDP traffic is permitted, local control is enabled, and the bulb IPs are current. Manual IP configuration will remain available when broadcast discovery is blocked.

