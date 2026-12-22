# This Source Code Form is subject to the terms of the Mozilla Public License, v. 2.0. 
# If a copy of the MPL was not distributed with this file, you can obtain one at https://mozilla.org/MPL/2.0/.

import pytest


@pytest.fixture(scope="function")
def empty_circuit():
	from optiqlab.models.circuits.circuit import Circuit
	
	return Circuit()


@pytest.fixture(scope="function")
def circuit_with_component(empty_circuit):
	from optiqlab.models import Component

	component = Component("c0", {"q0", "q1"})

	empty_circuit.add_component(component)
	empty_circuit.add_connection(component.q0, component.q1)

	return empty_circuit


def test_default(circuit_with_component):
	assert len(circuit_with_component.components)	== 1
	assert len(circuit_with_component.connections)	== 1


def test_add_component(empty_circuit):
	from optiqlab.models import Component

	component = Component("c0", {"q0", "q1"})
	empty_circuit.add_component(component)

	assert empty_circuit.components == {component.uid: component}


def test_add_connection(empty_circuit):
	from optiqlab.models import Component

	first	= Component("first", {"out"})
	second	= Component("second", {"in"})

	connection = empty_circuit.add_connection(first.out, second.ports["in"])

	assert empty_circuit.components == {first.uid: first, second.uid: second}
	assert empty_circuit.connections == [connection]
	assert connection.ports == (first.out, second.ports["in"])
	assert empty_circuit.get_connection(first.out) is connection
	assert empty_circuit.get_connection(second.ports["in"]) is connection


def test_invalid_add_connection_with_connection(empty_circuit):
	from optiqlab.models import Component

	first		= Component("first", {"out"})
	second		= Component("second", {"in"})
	connection	= empty_circuit.add_connection(first.out, second.ports["in"])

	with pytest.raises(TypeError, match="^A second port cannot be supplied with a connection.$"):
		empty_circuit.add_connection(connection, first.out)

	connection.disconnect()

	with pytest.raises(ValueError, match="^Cannot add a disconnected connection.$"):
		empty_circuit.add_connection(connection)


def test_invalid_add_connection_with_port(empty_circuit):
	from optiqlab.models import Component

	first	= Component("first", {"out"})

	with pytest.raises(
		TypeError,
		match="^Two ports must be supplied when not providing a connection.$",
	):
		empty_circuit.add_connection(first.out)


def test_invalid_add_connection_no_args(empty_circuit):
	with pytest.raises(TypeError, match="^Provide a connection or two ports.$"):
		empty_circuit.add_connection("test")


def test_add_existing_connection_adds_components(empty_circuit):
	from optiqlab.models import Component, Connection

	component	= Component("component", {"q0", "q1"})
	connection	= Connection(component.q0, component.q1)

	assert empty_circuit.add_connection(connection) is connection
	assert empty_circuit.components		== {component.uid: component}
	assert empty_circuit.connections	== [connection]


def test_add_connection_rejects_connected_ports_without_adding_components(empty_circuit):
	from optiqlab.models import Component

	component = Component("component", {"q0", "q1"})
	component.q0.connect_to(empty_circuit, component.q1)
	connection = empty_circuit.get_connection(component.q0)

	with pytest.raises(ValueError, match="already connected"):
		empty_circuit.add_connection(component.q0, component.q1)

	assert empty_circuit.connections == [connection]
	assert empty_circuit.get_connection(component.q1) is connection


def test_add_connection_rejects_duplicate_component_ids(empty_circuit):
	from optiqlab.models import Component

	first	= Component("first", {"out"})
	second	= Component("second", {"input"}, uid=str(first.uid))

	with pytest.raises(ValueError, match="different component"):
		empty_circuit.add_connection(first.out, second.input)

	assert empty_circuit.components						== {}
	assert empty_circuit.connections					== []
	assert empty_circuit.get_connection(first.out)		is None
	assert empty_circuit.get_connection(second.input)	is None


def test_direct_connection_is_not_registered(empty_circuit):
	from optiqlab.models import Component, Connection

	component = Component("component", {"q0", "q1"})

	empty_circuit.add_component(component)
	Connection(component.q0, component.q1)

	assert empty_circuit.connections == []


def test_get_component(empty_circuit):
	from optiqlab.models import Component

	component = Component("component", {"q0"})

	empty_circuit.add_component(component)

	assert empty_circuit.get_component(component.uid)		is component
	assert empty_circuit.get_component("non_existent_uid")	is None


def test_get_connection(empty_circuit):
	from optiqlab.models import Component, Connection

	component	= Component("component", {"q0", "q1"})
	connection	= Connection(component.q0, component.q1)

	empty_circuit.add_connection(connection)

	assert empty_circuit.get_connection(0)				is connection
	assert empty_circuit.get_connection(1)				is None
	assert empty_circuit.get_connection(component.q0)	is connection


def test_remove_component(empty_circuit):
	from optiqlab.models import Component

	component = Component("component", {"q0"})

	empty_circuit.add_component(component)
	empty_circuit.remove_component(component.uid)

	assert empty_circuit.components						== {}
	assert empty_circuit.get_connection(component.q0)	is None


def test_remove_connection(empty_circuit):
	from optiqlab.models import Component, Connection

	component	= Component("component", {"q0", "q1"})
	connection	= Connection(component.q0, component.q1)

	empty_circuit.add_connection(connection)
	empty_circuit.remove_connection(0)

	assert empty_circuit.connections == []


def test_remove_connection_out_of_range(empty_circuit):
    empty_circuit.remove_connection(0)

    assert empty_circuit.connections == []


def test_to_dict_and_from_dict(empty_circuit):
	from optiqlab.models import Component, Connection

	component	= Component("component", {"q0", "q1"})
	connection	= Connection(component.q0, component.q1)

	empty_circuit.add_component(component)
	empty_circuit.add_connection(connection)

	circuit_dict	= empty_circuit.to_dict()
	new_circuit		= empty_circuit.__class__.from_dict(circuit_dict)

	assert new_circuit.get_component(component.uid)	is not None
	assert new_circuit.get_connection(0)			is not None
	assert new_circuit.get_connection(0).ports[0]	is not None
	assert new_circuit.get_connection(0).ports[1]	is not None