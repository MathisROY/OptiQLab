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
	assert connection.delay == 1
	assert connection.ports[0].connection is connection
	assert connection.ports[1].connection is connection
	assert connection.ports[0] is q0
	assert connection.ports[1] is q1


def test_delay(connection):
	assert connection.delay == 1
	connection.delay = 2
	assert connection.delay == 2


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
	assert q0.connection is None
	assert q1.connection is None
	assert q2.connection is None
	assert q3.connection is None


def test_disconnect_no_side_effect(connection, q0, q2, q3):
	from optiqlab.models import Connection

	other_connection = Connection(q2, q3)

	connection._ports = (q0, q2)
	connection.disconnect()

	assert q0.connection is None
	assert q2.connection is other_connection