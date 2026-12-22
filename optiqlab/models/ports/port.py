# This Source Code Form is subject to the terms of the Mozilla Public License, v. 2.0. 
# If a copy of the MPL was not distributed with this file, you can obtain one at https://mozilla.org/MPL/2.0/.

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
	from optiqlab.models.circuits.circuit import Circuit
	from optiqlab.models.components.component import Component
	

from dataclasses import dataclass


@dataclass()
class Port:
	"""Base class for all ports."""

	_name: 			str	
	_component: 	Component	= None

	def __init__(self, name: str, component: Component) -> None:
		self.name		= name
		self.component  = component


	@property
	def name(self) -> str:
		"""Get the name of the port."""
		return self._name


	@name.setter
	def name(self, value: str) -> None:
		"""Set the name of the port."""
		if not value.strip():
			raise ValueError("Port name must not be empty.")

		if self._component is None:
			self._name = value
			return

		try:
			self._component._ports[value] = self._component._ports.pop(self._name)
		except KeyError:
			self._component._ports[value] = self
		
		self._name = value
	

	@property
	def component(self) -> Component:
		"""Get the component of the port."""
		return self._component


	@component.setter
	def component(self, value: Component) -> None:
		"""Set the component of the port."""

		if value is None:
			raise ValueError("Port must belong to a component.")

		if value == self._component:
			return

		if self._component is not None:
			if self.name in self._component._ports:
				self._component.remove_port(self)

		self._component = value

		if self.name not in value._ports:
			value.add_port(self)


	def connect_to(self, circuit: Circuit, port: Port) -> None:
		"""Connects this port to another port.

		Args:
			port: The port to connect to.
		
		Raises:
			ValueError: If either this port or the other port is already connected.
		"""

		circuit.add_connection(self, port)


	def is_connected(self, circuit: Circuit) -> bool:
		"""Checks if the port is connected."""

		return circuit.get_connection(self) is not None


	def get_connected_port(self, circuit: Circuit) -> Port | None:
		"""Get the port this port is connected to, if any."""
		connection = circuit.get_connection(self)
		if connection is not None:
			return connection.get_opposite(self)
		
		return None


	def disconnect(self, circuit: Circuit) -> None:
		"""Disconnects this port from its current connection."""		
		connection = circuit.get_connection(self)
		if connection is not None:
			circuit.remove_connection(connection)


	def is_connected_to(self, circuit: Circuit, port: Port) -> bool:
		"""Checks if this port is connected to the specified port."""
		connection = circuit.get_connection(self)
		return connection is not None and port in connection
