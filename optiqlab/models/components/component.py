# This Source Code Form is subject to the terms of the Mozilla Public License, v. 2.0. 
# If a copy of the MPL was not distributed with this file, you can obtain one at https://mozilla.org/MPL/2.0/.

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING
from uuid import UUID

if TYPE_CHECKING:
	from optiqlab.models.ports.port import Port


@dataclass()
class Component:
	"""Base class for all components.

	Attributes:
		name: 			Human-readable name of the component.
		description: 	Free text shown in the library list.
		ports: 			Ports of the component, including input, output, and bidirectional.
	"""

	name:			str
	_uid:			UUID
	_ports:		  	dict[str, Port]
	description:	str				= ""


	def __init__(self, name: str, ports: set[str], description: str = "", uid: str = None) -> None:
		from uuid import uuid4

		from optiqlab.models.ports.port import Port

		self.name 			= name
		self._uid			= uuid4() if uid is None else UUID(uid)
		self.description 	= description

		self._ports = {}
		for name in ports:
			Port(name, self)

		self.__post_init__()


	def __post_init__(self) -> None:
		"""Check the component.

		Raises:
			ValueError: If component name is empty.
			ValueError: If component has no ports.
		"""

		# Check name
		if not self.name.strip():
			raise ValueError("Component name must not be empty.")

		# Check ports
		if len(self.ports) == 0:
			raise ValueError("Component must have at least one port.")


	@property
	def uid(self) -> UUID:
		return self._uid
	

	def __getattr__(self, name: str) -> Port:
		ports = self.__dict__.get("_ports")
		if name in ports:
			return ports[name]
		raise AttributeError(f"{type(self).__name__!r} object has no attribute {name!r}")


	@property
	def ports(self) -> dict[str, Port]:
		return self._ports


	@ports.setter
	def ports(self, value: set[str]) -> None:
		from optiqlab.models.ports.port import Port

		common_port 	= self._ports.keys() & value
		new_ports 		= value - common_port
		removed_ports 	= self._ports.keys() - value

		if removed_ports == self._ports.keys():
			raise ValueError("Component must have at least one port.")

		# Remove ports that are no longer needed
		for port in removed_ports:
			del self._ports[port]

		# Add new ports that are needed
		for port in new_ports:
			self._ports[port] = Port(port, self)


	def add_port(self, port: Port | str) -> None:
		"""Adds a port to the component.

		Args:
			port: The port to add, either as a Port object or as a string name.
		"""

		if isinstance(port, str):
			port_name = port
		else:
			port_name = port.name

		if port_name in self._ports:
			raise ValueError(f"Port {port_name} already exists in component.")

		if isinstance(port, str):
			from optiqlab.models.ports.port import Port
			port = Port(port, self)

		self._ports[port.name] = port

		port.component = self


	def remove_port(self, port: Port | str) -> None:
		"""Removes a port from the component."""

		if isinstance(port, str):
			port = self._ports.get(port)
			if port is None:
				raise ValueError("Port is not part of the component.")
		elif port not in self.ports.values():
			raise ValueError("Port is not part of the component.")

		if len(self._ports) == 1:
			raise ValueError("Component must have at least one port.")

		del self._ports[port.name]


	def to_dict(self) -> dict:
		"""Returns a dictionary representation of the component."""

		return {
			"uid":			str(self._uid),
			"name":			self.name,
			"description":	self.description,
			"ports":		set(self._ports.keys())
		}


	@classmethod
	def from_dict(cls, data: dict) -> Component:
		"""Builds a component from the output of `to_dict`.

		Args:
			data: Dict with at least a "name"; other keys default when missing.

		Returns:
			The component.
		"""

		return cls(
			uid			= data.get("uid") or None,
			name		= data["name"],
			description	= data.get("description"),
			ports		= set(data.get("ports"))
		)