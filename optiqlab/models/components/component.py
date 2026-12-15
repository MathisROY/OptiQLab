# This Source Code Form is subject to the terms of the Mozilla Public License, v. 2.0. 
# If a copy of the MPL was not distributed with this file, you can obtain one at https://mozilla.org/MPL/2.0/.

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
	from optiqlab.models.ports.port import Port


@dataclass(eq=False)
class Component:
	"""Base class for all components.

	Attributes:
		name: 			Human-readable name of the component.
		description: 	Free text shown in the library list.
		ports: 			Ports of the component, including input, output, and bidirectional.
	"""

	_uid:			str
	name:			str
	_ports:		  	dict[str, Port]
	description:	str				= ""


	def __init__(self, name: str, ports: set[str], description: str = "", uid: str = None) -> None:
		from uuid import uuid4

		from optiqlab.models.ports.port import Port

		self._uid			= str(uuid4()) if uid is None else uid
		self.name 			= name
		self._ports 		= { name: Port(name, self) for name in ports }
		self.description 	= description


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
	def uid(self) -> str:
		return self._uid
	

	@property
	def ports(self) -> dict[str, Port]:
		return self._ports


	@ports.setter
	def ports(self, value: set[str]) -> None:
		from optiqlab.models.ports.port import Port

		common_port 	= self._ports.keys() & value
		new_ports 		= value - common_port
		removed_ports 	= self._ports.keys() - value

		# Remove ports that are no longer needed
		for port in removed_ports:
			del self._ports[port]

		# Add new ports that are needed
		for port in new_ports:
			self._ports[port] = Port(port, self)


	def to_dict(self) -> dict:
		"""Returns a dictionary representation of the component."""

		return {
			"uid":			self._uid,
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
			uid			= data.get("uid"),
			name		= data["name"],
			description	= data.get("description", ""),
			ports		= set(data.get("ports", []))
		)