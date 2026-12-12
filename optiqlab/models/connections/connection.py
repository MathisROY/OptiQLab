# This Source Code Form is subject to the terms of the Mozilla Public License, v. 2.0. 
# If a copy of the MPL was not distributed with this file, you can obtain one at https://mozilla.org/MPL/2.0/.

from dataclasses import dataclass

from optiqlab.models.ports.port import Port


@dataclass(eq=False)
class Connection:
	"""
	Base class for connections between ports.

	Attributes:
		ports: 	Tuple containing the two ports involved in the connection. 
				The second port can be None if not connected.
	"""

	ports: tuple[Port, Port | None]


	def __contains__(self, port: Port):
		"""
		Checks if a port is part of the connection.
	
		Args:
			port: The port to check.

		Returns:
			bool: True if the port is part of the connection, False otherwise.
		"""
		
		return port in self.ports


	def get_opposite_port(self, port: Port) -> Port | None:
		"""
		Returns the opposite port in the connection.

		Args:
			port: The port for which the opposite is sought.

		Returns:
			Port | None: The opposite port if it exists, None otherwise.

		Raises:
			ValueError: If the port is not part of the connection.
		"""

		if port == self.ports[0]:
			return self.ports[1]
		elif port == self.ports[1]:
			return self.ports[0]
		else:
			raise ValueError("Port is not part of the connection.")


	def is_connected(self) -> bool:
		"""
		Checks if both ports in the connection are connected.

		Returns:
			bool: True if both ports are connected, False otherwise.
		"""

		return self.ports[1] is not None
	

	def is_connected_to(self, port: Port) -> bool:
		"""
		Checks if the connection is connected to the specified port.

		Args:
			port: The port to check.

		Returns:
			bool: True if the connection is connected to the port, False otherwise.
		"""

		return port in self.ports


	def __del__(self):
		"""Remove connection"""

		for port in self.ports:
			if port is not None:
				port.connection = Connection(ports=(port, None))
		super().__del__()
