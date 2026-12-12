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

	_ports: tuple[Port | None, Port | None]
	_delay: int	 							= 0


	@property
	def delay(self) -> int:
		"""Get the delay of the connection."""
		return self._delay


	@delay.setter
	def delay(self, value: int) -> None:
		"""Set the delay of the connection.

		Args:
			value: The new delay value.

		Raises:
			ValueError: If the delay is negative.
		"""

		if value < 0:
			raise ValueError("Delay must be a non-negative integer.")
		
		self._delay = value


	def __contains__(self, port: Port):
		"""
		Checks if a port is part of the connection.
	
		Args:
			port: The port to check.

		Returns:
			bool: True if the port is part of the connection, False otherwise.
		"""
		
		return port in self._ports


	def add(self, port: Port) -> None:
		"""
		Adds a port to the connection.

		Args:
			port: The port to add.

		Raises:
			ValueError: If both ports are already connected.
		"""

		if self._ports[0] is None:
			self._ports = (port, self._ports[1])
			port.connection = self
		elif self._ports[1] is None:
			self._ports = (self._ports[0], port)
			port.connection = self
		else:
			raise ValueError("Both ports are already connected.")


	def remove(self, port: Port) -> None:
		"""
		Removes a port from the connection.

		Args:
			port: The port to remove.

		Raises:
			ValueError: If the port is not part of the connection.
		"""

		if port == self._ports[0]:
			self._ports = (None, self._ports[1])
		elif port == self._ports[1]:
			self._ports = (self._ports[0], None)
		else:
			raise ValueError("Port is not part of the connection.")


	def get_opposite(self, port: Port) -> Port | None:
		"""
		Returns the opposite port in the connection.

		Args:
			port: The port for which the opposite is sought.

		Returns:
			Port | None: The opposite port if it exists, None otherwise.

		Raises:
			ValueError: If the port is not part of the connection.
		"""

		if port == self._ports[0]:
			return self._ports[1]
		elif port == self._ports[1]:
			return self._ports[0]
		else:
			raise ValueError("Port is not part of the connection.")


	def is_connected(self) -> bool:
		"""
		Checks if both ports in the connection are connected (i.e., the second port is not None).

		Returns:
			bool: True if both ports are connected, False otherwise.
		"""

		return self._ports[0] is not None and self._ports[1] is not None
	

	def is_connected_to(self, port: Port) -> bool:
		"""
		Checks if the connection is connected to the specified port.

		Args:
			port: The port to check.

		Returns:
			bool: True if the connection is connected to the port, False otherwise.
		"""

		return port in self._ports


	def disconnect(self) -> None:
		"""
		Disconnects both ports in the connection.
		"""

		for port in self._ports:
			if port is not None:
				port.connection = Connection(ports=(port, None))
		self._ports = (None, None)


	def __del__(self):
		"""Remove connection"""

		self.disconnect()
