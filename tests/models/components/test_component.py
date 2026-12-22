# This Source Code Form is subject to the terms of the Mozilla Public License, v. 2.0. 
# If a copy of the MPL was not distributed with this file, you can obtain one at https://mozilla.org/MPL/2.0/.

import pytest

from optiqlab.models import Component


@pytest.fixture(scope="function")
def component1():
	return Component("c1", {"q0", "q1"})


@pytest.fixture(scope="function")
def component2():
	return Component("c2", {"q2", "q3"})


def test_default(component1):
	assert component1.name			== "c1"
	assert component1.description	== ""
	assert component1.uid.version	== 4
	assert "q0"						in component1.ports
	assert "q1"						in component1.ports
	assert component1.uid			is not None
	

@pytest.mark.parametrize("name", ["c1", "T-E-S-T", "T.E.S.T", "T_E_S_T"])
def test_name(name):
	component = Component(name, {"q0"})

	assert component.name == name


@pytest.mark.parametrize("name", ["", " ", "  ", "\t", "\n"])
def test_invalid_name(name):
	with pytest.raises(ValueError, match=r"^Component name must not be empty.$"):
		Component(name, {"q0"})
	

@pytest.mark.parametrize(
    "uid",
    ["20f5484b88ae49b08af03a389b4917dd", "20f5484b-88ae-49b0-8af0-3a389b4917dd"],
)
def test_uid(uid):
	component = Component("c0", {"q0"}, uid=uid)

	assert str(component.uid).replace("-", "") == uid.replace("-", "")


@pytest.mark.parametrize("uid", ["abc", "123", "not-a-uuid"])
def test_invalid_uid(uid):
	with pytest.raises(ValueError):
		Component("c0", {"q0"}, uid=uid)


def test_invalid_attribute(component1):
	with pytest.raises(
		AttributeError,
		match=r"^'Component' object has no attribute 'invalid_attribute'$",
	):
		_ = component1.__getattr__("invalid_attribute")


@pytest.mark.parametrize("ports", [{"q0"}, {"q0", "q1"}, {"M-y P.O.R_T_"}])
def test_ports(ports):
	component = Component("c0", ports)

	for port in ports:
		assert port in component.ports

	assert len(component.ports) == len(ports)


@pytest.mark.parametrize("ports", [set(), {}])
def test_invalid_ports(ports):
	with pytest.raises(ValueError, match=r"^Component must have at least one port.$"):
		Component("c0", ports)


@pytest.mark.parametrize("description", ["c0 gate", "", None])
def test_description(description):
	component = Component("c0", {"q0"}, description=description)

	assert component.description == description


def test_port_setter_add(component1):
	component1.ports = {"q0", "q1", "q2"}

	assert "q1"						in component1.ports
	assert len(component1.ports)	== 3


def test_port_setter_remove(component1):
	component1.ports = {"q0", "q1"}

	assert "q1"						in component1.ports
	assert "q2"						not in component1.ports
	assert len(component1.ports)	== 2


def test_port_setter_no_change(component1):
	component1.ports = {"q0", "q1"}

	assert len(component1.ports)	== 2
	assert "q0"						in component1.ports
	assert "q1"						in component1.ports


def test_port_setter_remove_all(component1):
	with pytest.raises(ValueError, match=r"^Component must have at least one port.$"):
		component1.ports = set()


def test_add_port_from_another_component(component1, component2):
	component1.add_port(component2.ports["q2"])

	assert "q2"						in component1.ports
	assert len(component1.ports)	== 3


def test_add_port_by_name(component2):
	component2.add_port("q1")

	assert "q1"						in component2.ports
	assert len(component2.ports)	== 3


def test_add_invalid_port(component1):
	with pytest.raises(ValueError, match=r"^Port q0 already exists in component.$"):
		component2 = Component("c2", {"q0"})
		component1.add_port(component2.ports["q0"])
	
	with pytest.raises(ValueError, match=r"^Port q0 already exists in component.$"):
		component1.add_port(component1.ports["q0"])
		
	with pytest.raises(ValueError, match=r"^Port q0 already exists in component.$"):
		component1.add_port("q0")


def test_remove_port(component1):
	component1.remove_port(component1.ports["q0"])

	assert "q0"						not in component1.ports
	assert len(component1.ports)	== 1


def test_remove_invalid_port(component1, component2):
	with pytest.raises(ValueError, match=r"^Port is not part of the component.$"):
		component1.remove_port(component2.ports["q2"])

	with pytest.raises(ValueError, match=r"^Port is not part of the component.$"):
		component1.remove_port("q2")

	with pytest.raises(ValueError, match=r"^Component must have at least one port.$"):
		component1.remove_port("q0")
		component1.remove_port("q1")


def test_remove_port_by_name(component1):
	component1.remove_port("q0")

	assert "q0"						not in component1.ports
	assert len(component1.ports)	== 1


def test_component_to_dict_and_from_dict():
	component		= Component("c0", {"q0"}, description="c0 gate")
	component_dict	= component.to_dict()
	new_component	= Component.from_dict(component_dict)

	assert new_component.uid				== component.uid
	assert new_component.name				== component.name
	assert new_component.description		== component.description
	assert set(new_component.ports.keys())	== set(component.ports.keys())
