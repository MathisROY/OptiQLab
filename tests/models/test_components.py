# This Source Code Form is subject to the terms of the Mozilla Public License, v. 2.0. 
# If a copy of the MPL was not distributed with this file, you can obtain one at https://mozilla.org/MPL/2.0/.

import pytest


def test_component():
	from optiqlab.models import Component

	# Initialization

	with pytest.raises(ValueError, match="Component name must not be empty."):
		Component("", {"q0"})

	with pytest.raises(ValueError, match="Component must have at least one port."):
		Component("c0", set())

	component = Component("c0", {"q0"}, description="c0 gate")

	assert component is not None
	assert component.name == "c0"
	assert component.description == "c0 gate"
	assert "q0" in component.ports

	# UID

	assert component.uid

	# Ports

	assert len(component.ports) == 1
	assert "q0" in component.ports

	# Adding a new port should succeed.
	component.ports = {"q0", "q1"}
	assert len(component.ports) == 2
	assert "q1" in component.ports
	assert "q0" in component.ports

	# Removing a port should succeed.
	component.ports = {"q1"}
	assert len(component.ports) == 1
	assert "q1" in component.ports

	# Setting the same ports should leave them unchanged.
	component.ports = {"q1"}
	assert len(component.ports) == 1
	assert "q1" in component.ports

	# Removing all ports should raise an error.
	with pytest.raises(ValueError, match="Component must have at least one port."):
		component.ports = set()

	# Add port
	side_component = Component("c1", {"q0", "q1"}, description="c1 gate")

	# Adding an existing port from another component should raise an error.
	with pytest.raises(ValueError, match="Port q1 already exists in component."):
		component.add_port(side_component.ports["q1"])

	# Adding an existing port from the same component should raise an error.
	with pytest.raises(ValueError, match="Port q1 already exists in component."):
		component.add_port(component.ports["q1"])

	# Adding an existing port by name should raise an error.
	with pytest.raises(ValueError, match="Port q1 already exists in component."):
		component.add_port("q1")

	# Adding a new port from another component should succeed.
	component.add_port(side_component.ports["q0"])
	assert "q0" in component.ports
	assert len(component.ports) == 2

	# Adding a new port by name should succeed.
	component.add_port("q2")
	assert "q2" in component.ports
	assert len(component.ports) == 3

	# Remove port
	# Removing a port that is not part of the component should raise an error.
	with pytest.raises(ValueError, match="Port is not part of the component."):
		component.remove_port(side_component.ports["q1"])

	# Removing a port by name when it is not part of the component should raise an error.
	with pytest.raises(ValueError, match="Port is not part of the component."):
		component.remove_port("q3")

	# Removing an existing port should succeed.
	component.remove_port(component.ports["q0"])
	assert "q0" not in component.ports
	assert len(component.ports) == 2

	# Removing a port by name should succeed.
	component.remove_port("q2")
	assert "q2" not in component.ports
	assert len(component.ports) == 1

	# Dictionary serialization

	component_dict = component.to_dict()
	new_component = Component.from_dict(component_dict)
	assert new_component.uid == component.uid
	assert new_component.name == component.name
	assert new_component.description == component.description
	assert set(new_component.ports.keys()) == set(component.ports.keys())


def test_port():
	from optiqlab.models import Component

	# Initialization
	component = Component("c0", {"q0", "q1"}, description="c0 gate")
	side_component = Component("c1", {"q2", "q3"}, description="c1 gate")
	port = component.ports["q0"]
	assert port.name == "q0"
	assert port.component is component
	assert port.connection is None

	# Component
	port.component = side_component
	assert port.component is side_component
	assert port in side_component.ports.values()

	# Name
	with pytest.raises(ValueError, match="Port name must not be empty."):
		port.name = ""
	port.name = "q5"
	assert port.name == "q5"
	assert side_component.ports["q5"] is port
	assert "q0" not in side_component.ports

	# Connection
	# Connecting the port to another port should establish a connection between them.
	other_port = side_component.ports["q2"]
	port.connect_to(other_port)
	assert port.is_connected()
	assert other_port.is_connected()
	assert port.is_connected_to(other_port)
	assert other_port.is_connected_to(port)
	assert port.get_connected_port() is other_port
	assert other_port.get_connected_port() is port

	# Disconnecting the port should remove the connection between them.
	port.disconnect()
	assert not port.is_connected()
	assert not other_port.is_connected()
	assert port.get_connected_port() is None
	assert other_port.get_connected_port() is None

	# Connect to self
	port.connect_to(port)
	assert port.is_connected()
	assert port.is_connected_to(port)
	assert port.get_connected_port() is port


def test_connection():
	from optiqlab.models import Component, Connection

	component = Component("c0", {"q0", "q1", "q2", "q3"})
	port1 = component.ports["q0"]
	port2 = component.ports["q1"]
	port3 = component.ports["q2"]
	port4 = component.ports["q3"]

	# Initialization
	connection = Connection(port1, port2, delay=1)
	assert connection.delay == 1
	assert connection.ports == (port1, port2)

	# Delay
	with pytest.raises(ValueError, match="Delay must be a positive integer."):
		connection.delay = 0
	with pytest.raises(ValueError, match="Delay must be a positive integer."):
		connection.delay = -1

	# Set ports
	connection.ports = (port3, port4)
	assert port1.connection is None
	assert port2.connection is None
	assert port3.connection is connection
	assert port4.connection is connection
	assert port1 not in connection.ports
	assert port2 not in connection.ports
	assert port3 in connection.ports
	assert port4 in connection.ports

	# Get opposite port
	assert connection.get_opposite(port3) is port4
	assert connection.get_opposite(port4) is port3
	with pytest.raises(ValueError, match="Port is not part of the connection."):
		connection.get_opposite(port1)
	with pytest.raises(ValueError, match="Port is not part of the connection."):
		connection.get_opposite(port2)

	# Is connected to port
	assert not connection.is_connected_to(port1)
	assert not connection.is_connected_to(port2)
	assert connection.is_connected_to(port3)
	assert connection.is_connected_to(port4)

	# Disconnect
	connection.disconnect()
	assert not connection.is_connected_to(port1)
	assert not connection.is_connected_to(port2)
	assert not connection.is_connected_to(port3)
	assert not connection.is_connected_to(port4)
	assert port1.connection is None
	assert port2.connection is None
	assert port3.connection is None
	assert port4.connection is None
