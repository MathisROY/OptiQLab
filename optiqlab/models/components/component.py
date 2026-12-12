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
	
	name:			str
	ports:		  	dict[str, Port]
	description:	str				= ""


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


	def to_dict(self) -> dict:
		"""Returns a JSON-friendly description, restorable with `from_dict`.

		Ports are stored by name only, complex matrix entries as [real, imaginary] pairs.
		"""

		return {
			"name":			self.name,
			"description":	self.description,
			"ports":		{ name: port.to_dict() for name, port in self.ports.items() }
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
			name		= data["name"],
			description	= data.get("description", ""),
			ports		= {
				name: Port.from_dict(port)
				for name, port in data.get("ports", {}).items()
			}
		)