# This Source Code Form is subject to the terms of the Mozilla Public License, v. 2.0. 
# If a copy of the MPL was not distributed with this file, you can obtain one at https://mozilla.org/MPL/2.0/.

import pytest

from optiqlab.models import Component, Port
from optiqlab.models.circuits.circuit import Circuit


@pytest.fixture(scope="function")
def circuit():
	return Circuit()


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
	assert port_q2.name			== "q2"
	assert port_q2.component	is component_c1


@pytest.mark.parametrize("name", ["q0", "q.1", "q-2", "q_3", "q\\2"])
def test_name(name, component_c0):
	port = Port(name, component_c0)

	assert port.name	== name
	assert name			in component_c0.ports
	assert "not in"		not in component_c0.ports


@pytest.mark.parametrize("name", ["", " ", "\t", "\n"])
def test_invalid_name(name, component_c0):
	with pytest.raises(ValueError, match=r"^Port name must not be empty.$"):
		Port(name, component_c0)


def test_modify_name(component_c0):
	port = Port("q0", component_c0)

	port.name = "q1"

	assert port.name	== "q1"
	assert "q1"			in component_c0.ports
	assert "q0"			not in component_c0.ports


def test_component(component_c0, component_c1):
	port = Port("q0", component_c0)

	port.component = component_c1

	assert port.component	is component_c1
	assert port				in component_c1.ports.values()
	assert port				not in component_c0.ports.values()


def test_invalid_component():
	with pytest.raises(ValueError, match=r"^Port must belong to a component.$"):
		Port("q0", None)


def test_modify_component(component_c0, component_c1):
	port = Port("q0", component_c0)

	port.component = component_c1

	assert port.component	is component_c1
	assert port				in component_c1.ports.values()
	assert port				not in component_c0.ports.values()


def test_connect_to(circuit, port_q2, port_q1):
	port_q1.connect_to(circuit, port_q2)

	assert port_q1.is_connected(circuit)
	assert port_q2.is_connected(circuit)
	assert port_q1.is_connected_to(circuit, port_q2)
	assert port_q2.is_connected_to(circuit, port_q1)


def test_connect_to_self(circuit, port_q2):
	port_q2.connect_to(circuit, port_q2)

	assert port_q2.is_connected(circuit)
	assert port_q2.is_connected_to(circuit, port_q2)
	assert port_q2.get_connected_port(circuit) 			is port_q2


def test_connect_to_invalid(circuit, port_q1, port_q2):
	port_q1.connect_to(circuit, port_q1)

	with pytest.raises(ValueError, match=r"^Port q1 is already connected.$"):
		port_q1.connect_to(circuit, port_q2)

	with pytest.raises(ValueError, match=r"^Port q1 is already connected.$"):
		port_q2.connect_to(circuit, port_q1)


def test_is_connected(circuit, port_q1, port_q2):
	assert not port_q1.is_connected(circuit)
	assert not port_q2.is_connected(circuit)

	port_q1.connect_to(circuit, port_q2)

	assert port_q1.is_connected(circuit)
	assert port_q2.is_connected(circuit)


def test_get_connected_port(circuit, port_q1, port_q2):
	assert port_q1.get_connected_port(circuit) is None
	assert port_q2.get_connected_port(circuit) is None

	port_q1.connect_to(circuit, port_q2)

	assert port_q1.get_connected_port(circuit) is port_q2
	assert port_q2.get_connected_port(circuit) is port_q1


def test_disconnect(circuit, port_q1, port_q2):
	port_q1.connect_to(circuit, port_q2)
	port_q1.disconnect(circuit)

	assert not port_q1.is_connected(circuit)
	assert not port_q2.is_connected(circuit)


def test_is_connected_to(circuit, port_q1, port_q2):
	assert not port_q1.is_connected_to(circuit, port_q2)

	port_q1.connect_to(circuit, port_q2)

	assert port_q1.is_connected_to(circuit, port_q2)
	assert port_q2.is_connected_to(circuit, port_q1)


def test_shared_ports_have_independent_circuit_connections(circuit, port_q1, port_q2):
	other_circuit = Circuit()

	port_q1.connect_to(circuit, port_q2)
	port_q1.connect_to(other_circuit, port_q1)

	assert port_q1.get_connected_port(circuit)			is port_q2
	assert port_q1.get_connected_port(other_circuit)	is port_q1

	port_q1.disconnect(circuit)

	assert not port_q1.is_connected(circuit)
	assert not port_q2.is_connected(circuit)
	assert port_q1.get_connected_port(other_circuit)	is port_q1
