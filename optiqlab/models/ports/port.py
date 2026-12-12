# This Source Code Form is subject to the terms of the Mozilla Public License, v. 2.0. 
# If a copy of the MPL was not distributed with this file, you can obtain one at https://mozilla.org/MPL/2.0/.

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
	from optiqlab.models.connections.connection import Connection


from dataclasses import dataclass


@dataclass(eq=False)
class Port:
	"""Base class for all ports."""

	name: 		str	
	connection: Connection | None	= None

	def __post_init__(self) -> None:
		"""Initialize the port with a connection if not already set.

			Raises:
				ValueError: If the port name is empty.
		"""

		if not self.name.strip():
			raise ValueError("Port name must not be empty.")

		if self.connection is None:
			from optiqlab.models.connections.connection import Connection
			object.__setattr__(self, 'connection', Connection(ports=(self, None)))


	def is_connected(self) -> bool:
		"""Checks if the port is connected."""

		return self.connection.is_connected()


	def connect_to(self, port: Port) -> None:
		"""Connects this port to another port.

		Args:
			port: The port to connect to.
		
		Raises:
			ValueError: If either this port or the other port is already connected.
		"""

		from optiqlab.models.connections.connection import Connection
		
		if self.is_connected():
			raise ValueError(f"Port {self.name} is already connected.")
		if port.is_connected():
			raise ValueError(f"Port {port.name} is already connected.")

		connection 		= Connection(ports=(self, port))
		self.connection = connection
		port.connection = connection


	def disconnect(self) -> None:
		"""Disconnects this port from its current connection."""
		
		from optiqlab.models.connections.connection import Connection
		
		if self.connection and self.connection.is_connected():
			if self.connection.ports[0] == self:
				opposite = self.connection.ports[1]
			else:
				opposite = self.connection.ports[0]
			
			opposite.connection = Connection(ports=(opposite, None))
		
		self.connection = Connection(ports=(self, None))
