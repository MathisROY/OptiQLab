# This Source Code Form is subject to the terms of the Mozilla Public License, v. 2.0. 
# If a copy of the MPL was not distributed with this file, you can obtain one at https://mozilla.org/MPL/2.0/.

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
	from optiqlab.models.components.component import Component
	from optiqlab.models.connections.connection import Connection
	

from dataclasses import dataclass


@dataclass(eq=False)
class Port:
	"""Base class for all ports."""

	_name: 		str	
	_component:  Component
	_connection: Connection | None	= None

	def __init__(self, name: str, component: Component) -> None:
		self._name		= name
		self.component(component)

	def __post_init__(self) -> None:
		"""Initialize the port with a connection if not already set.

			Raises:
				ValueError: If the port name is empty.
		"""

		if not self._name.strip():
			raise ValueError("Port name must not be empty.")


	@property
	def connection(self) -> Connection | None:
		"""Get the connection of the port."""
		return self._connection


	@property
	def component(self) -> Component:
		"""Get the component of the port."""
		return self._component


	@component.setter
	def component(self, value: Component) -> None:
		"""Set the component of the port."""

		if value == self._component:
			return

		if self._component is not None:
			self._component.remove_port(self)

		value.add_port(self)
		
		self._component = value


	def is_connected(self) -> bool:
		"""Checks if the port is connected."""

		return self._connection is not None and self._connection.is_connected()


	def connect_to(self, port: Port) -> None:
		"""Connects this port to another port.

		Args:
			port: The port to connect to.
		
		Raises:
			ValueError: If either this port or the other port is already connected.
		"""

		from optiqlab.models.connections.connection import Connection
		
		if self.is_connected():
			raise ValueError(f"Port {self._name} is already connected.")
		if port.is_connected():
			raise ValueError(f"Port {port._name} is already connected.")

		self._connection = Connection()
		self._connection.add(self)
		self._connection.add(port)


	def get_connected_port(self) -> Port | None:
		"""Get the port this port is connected to, if any."""
		if self._connection:
			return self._connection.get_opposite(self)
		
		return None


	def disconnect(self) -> None:
		"""Disconnects this port from its current connection."""
		
		from optiqlab.models.connections.connection import Connection
		
		if self._connection and self._connection.is_connected():
			if self._connection._ports[0] == self:
				opposite = self._connection._ports[1]
			else:
				opposite = self._connection._ports[0]
			
			opposite._connection = Connection(ports=(opposite, None))
		
		self._connection = Connection(ports=(self, None))


	def is_connected_to(self, port: Port) -> bool:
		"""Checks if this port is connected to the specified port."""

		return self._connection is not None and port in self._connection._ports
