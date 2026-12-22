# This Source Code Form is subject to the terms of the Mozilla Public License, v. 2.0. 
# If a copy of the MPL was not distributed with this file, you can obtain one at https://mozilla.org/MPL/2.0/.

import pytest


@pytest.fixture(scope="function")
def component():
	from optiqlab.models import Component

	return Component("c0", {"q0", "q1", "q2", "q3"})


@pytest.fixture(scope="function")
def q0(component):
	return component.ports["q0"]


@pytest.fixture(scope="function")
def q1(component):
	return component.ports["q1"]


@pytest.fixture(scope="function")
def q2(component):
	return component.ports["q2"]


@pytest.fixture(scope="function")
def q3(component):
	return component.ports["q3"]


@pytest.fixture(scope="function")
def connection(q0, q1):
	from optiqlab.models import Connection

	return Connection(q0, q1)


def test_default(connection, q0, q1):
	assert connection.delay		== 1
	assert connection.ports[0]	is q0
	assert connection.ports[1]	is q1


def test_delay(connection):
	assert connection.delay		== 1

	connection.delay = 2

	assert connection.delay		== 2


@pytest.mark.parametrize("invalid_delay", [0, -1])
def test_invalid_delay(connection, invalid_delay):
	with pytest.raises(ValueError, match=r"^Delay must be a positive integer.$"):
		connection.delay = invalid_delay


def test_ports(connection, q0, q1):
	assert connection.ports[0] is q0
	assert connection.ports[1] is q1


def test_port_setter(connection):
	from optiqlab.models import Component

	component = Component("c1", {"q0", "q1"})

	q2 = component.ports["q0"]
	q3 = component.ports["q1"]

	connection.ports = (q2, q3)

	assert connection.ports[0] is q2
	assert connection.ports[1] is q3


def test_contains(connection, q0, q1, q2, q3):
	assert q0 in connection.ports
	assert q1 in connection.ports
	assert q2 not in connection.ports
	assert q3 not in connection.ports


def test_get_opposite(connection, q0, q1):
	assert connection.get_opposite(q0) is q1
	assert connection.get_opposite(q1) is q0


def test_get_opposite_invalid(connection, q2):
	with pytest.raises(ValueError, match=r"^Port is not part of the connection.$"):
		connection.get_opposite(q2)


def test_is_connected_to(connection, q0, q1, q2, q3):
	assert connection.is_connected_to(q0)
	assert connection.is_connected_to(q1)
	assert not connection.is_connected_to(q2)
	assert not connection.is_connected_to(q3)


def test_disconnect(connection, q0, q1, q2, q3):
	connection.disconnect()

	assert not connection.is_connected_to(q0)
	assert not connection.is_connected_to(q1)
	assert not connection.is_connected_to(q2)
	assert not connection.is_connected_to(q3)


def test_disconnect_no_side_effect(connection, q2, q3):
	from optiqlab.models import Connection

	other_connection = Connection(q2, q3)

	connection.disconnect()

	assert other_connection.ports == (q2, q3)


def test_exist(connection):
	assert connection.exist() is True

	connection.disconnect()

	assert connection.exist() is False


@pytest.mark.parametrize("missing_index", [0, 1])
def test_exist_with_missing_port(connection, monkeypatch, missing_index):
	ports = list(connection.ports)
	ports[missing_index] = None
	monkeypatch.setattr(connection, "_ports", tuple(ports))

	assert connection.exist() is False


@pytest.mark.parametrize("missing_index", [0, 1])
def test_exist_with_missing_component(connection, monkeypatch, missing_index):
	monkeypatch.setattr(connection.ports[missing_index], "_component", None)

	assert connection.exist() is False


def test_to_dict_and_from_dict(connection, q0, q1):
	from optiqlab.models.circuits.circuit import Circuit

	env = Circuit()

	env.add_component(q0.component)
	env.add_component(q1.component)

	data			= connection.to_dict()
	new_connection	= connection.__class__.from_dict(data, env)

	assert new_connection.ports[0]	is q0
	assert new_connection.ports[1]	is q1
	assert new_connection.delay		== connection.delay


def test_circuit_serialization_round_trip(connection, q0, q1):
	from optiqlab.models.circuits.circuit import Circuit

	circuit = Circuit()

	circuit.add_component(q0.component)
	circuit.add_component(q1.component)
	circuit.add_connection(connection)
	connection.delay = 3

	restored			= Circuit.from_dict(circuit.to_dict())
	component			= restored.get_component(q0.component.uid)
	restored_connection	= restored.get_connection(0)

	assert component 							is not None
	assert restored_connection					is not None
	assert restored_connection.ports			== (component.ports["q0"], component.ports["q1"])
	assert restored_connection.delay			== 3
	assert restored.get_connection(component.ports["q0"])	is restored_connection
	assert restored.get_connection(component.ports["q1"])	is restored_connection


@pytest.mark.parametrize("missing", ["component", "port"])
def test_from_dict_rejects_missing(connection, q0, missing):
	from uuid import uuid4

	from optiqlab.models.circuits.circuit import Circuit
	from optiqlab.models.connections.connection import Connection

	circuit = Circuit()

	circuit.add_component(q0.component)

	data = connection.to_dict()

	if missing == "component":
		data["components"][0] = uuid4()
	else:
		data["ports"][0] = "missing"

	with pytest.raises(ValueError, match=f"^{missing.capitalize()} .* not found"):
		Connection.from_dict(data, circuit)