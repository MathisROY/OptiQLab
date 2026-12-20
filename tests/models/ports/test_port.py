# This Source Code Form is subject to the terms of the Mozilla Public License, v. 2.0. 
# If a copy of the MPL was not distributed with this file, you can obtain one at https://mozilla.org/MPL/2.0/.

import pytest

from optiqlab.models import Component, Port


@pytest.fixture(scope="function")
def component_c0():
	return Component("c0", {"0"})

@pytest.fixture(scope="function")
def component_c1():
	return Component("c1", {"q2", "q3"})

@pytest.fixture(scope="function")
def port_q2(component_c1):
	return Port("q2", component_c1)

@pytest.fixture(scope="function")
def port_q1(component_c1):
	return Port("q1", component_c1)


def test_init(component_c1, port_q2):
	assert port_q2.name == "q2"
	assert port_q2.component is component_c1
	assert port_q2.connection is None


@pytest.mark.parametrize("name", ["q0", "q.1", "q-2", "q_3", "q\\2"])
def test_name(name, component_c0):
	port = Port(name, component_c0)

	assert port.name == name
	assert name in component_c0.ports
	assert "not in" not in component_c0.ports


@pytest.mark.parametrize("name", ["", " ", "\t", "\n"])
def test_invalid_name(name, component_c0):
	with pytest.raises(ValueError, match=r"^Port name must not be empty.$"):
		Port(name, component_c0)


def test_modify_name(component_c0):
	port = Port("q0", component_c0)

	port.name = "q1"

	assert port.name == "q1"
	assert "q1" in component_c0.ports
	assert "q0" not in component_c0.ports


def test_component(component_c0, component_c1):
	port = Port("q0", component_c0)

	port.component = component_c1

	assert port.component is component_c1
	assert port in component_c1.ports.values()
	assert port not in component_c0.ports.values()


def test_invalid_component():
	with pytest.raises(ValueError, match=r"^Port must belong to a component.$"):
		Port("q0", None)


def test_modify_component(component_c0, component_c1):
	port = Port("q0", component_c0)

	port.component = component_c1

	assert port.component is component_c1
	assert port in component_c1.ports.values()
	assert port not in component_c0.ports.values()


def test_connection(port_q1):
	assert port_q1.connection is None


def test_invalid_connection(port_q1, port_q2):
	port_q1.connect_to(port_q1)
	port_q2.connect_to(port_q2)

	with pytest.raises(ValueError, match=r"^Cannot connect port to a connection it is not part of.$"):
		port_q1.connection = port_q2.connection


def test_connect_to(port_q2, port_q1):
	port_q1.connect_to(port_q2)

	assert port_q1.is_connected()
	assert port_q2.is_connected()
	assert port_q1.is_connected_to(port_q2)
	assert port_q2.is_connected_to(port_q1)


def test_connect_to_self(port_q2):
	port_q2.connect_to(port_q2)

	assert port_q2.is_connected()
	assert port_q2.is_connected_to(port_q2)
	assert port_q2.get_connected_port() is port_q2


def test_connect_to_invalid(port_q1, port_q2):
	port_q1.connect_to(port_q1)

	with pytest.raises(ValueError, match=r"^Port q1 is already connected.$"):
		port_q1.connect_to(port_q2)
	with pytest.raises(ValueError, match=r"^Port q1 is already connected.$"):
			port_q2.connect_to(port_q1)


def test_is_connected(port_q1, port_q2):
	assert not port_q1.is_connected()
	assert not port_q2.is_connected()

	port_q1.connect_to(port_q2)

	assert port_q1.is_connected()
	assert port_q2.is_connected()


def test_get_connected_port(port_q1, port_q2):
	assert port_q1.get_connected_port() is None
	assert port_q2.get_connected_port() is None

	port_q1.connect_to(port_q2)

	assert port_q1.get_connected_port() is port_q2
	assert port_q2.get_connected_port() is port_q1


def test_disconnect(port_q1, port_q2):
	port_q1.connect_to(port_q2)
	port_q1.disconnect()

	assert not port_q1.is_connected()
	assert not port_q2.is_connected()


def test_is_connected_to(port_q1, port_q2):
	assert not port_q1.is_connected_to(port_q2)

	port_q1.connect_to(port_q2)

	assert port_q1.is_connected_to(port_q2)
	assert port_q2.is_connected_to(port_q1)

	
