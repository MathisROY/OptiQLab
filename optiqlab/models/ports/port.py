# This Source Code Form is subject to the terms of the Mozilla Public License, v. 2.0. 
# If a copy of the MPL was not distributed with this file, you can obtain one at https://mozilla.org/MPL/2.0/.

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
	from optiqlab.models.components.component import Component
	from optiqlab.models.connections.connection import Connection
	

from dataclasses import dataclass


@dataclass()
class Port:
	"""Base class for all ports."""

	_name: 		str	
	_component:  Component 			= None		
	_connection: Connection | None	= None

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


	@property
	def connection(self) -> Connection | None:
		"""Get the connection of the port."""
		return self._connection


	@connection.setter
	def connection(self, value: Connection | None) -> None:
		"""Set the connection of the port."""
		if self._connection is value:
			return

		if self._connection is not None:
			temp = self._connection
			self._connection = None
			temp.disconnect()

		if value is None:
			self._connection = None
			return
		
		if self in value:
			self._connection = value
		else:
			raise ValueError("Cannot connect port to a connection it is not part of.")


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

		self._connection = Connection(self, port)


	def is_connected(self) -> bool:
		"""Checks if the port is connected."""

		return self._connection is not None


	def get_connected_port(self) -> Port | None:
		"""Get the port this port is connected to, if any."""
		if self._connection:
			return self._connection.get_opposite(self)
		
		return None


	def disconnect(self) -> None:
		"""Disconnects this port from its current connection."""		
		if self._connection:
			self._connection.disconnect()


	def is_connected_to(self, port: Port) -> bool:
		"""Checks if this port is connected to the specified port."""

		return self._connection is not None and port in self._connection._ports
