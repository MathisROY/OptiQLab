# This Source Code Form is subject to the terms of the Mozilla Public License, v. 2.0. 
# If a copy of the MPL was not distributed with this file, you can obtain one at https://mozilla.org/MPL/2.0/.

from dataclasses import dataclass

from optiqlab.models.ports.port import Port


@dataclass()
class Connection:
	"""
	Base class for connections between ports.

	Attributes:
		ports: 	Tuple containing the two ports involved in the connection. 
				The second port can be None if not connected.
	"""

	_ports: tuple[Port, Port]
	_delay: int


	def __init__(self, port1: Port, port2: Port, delay: int = 1) -> None:
		self._ports = (port1, port2)
		self.delay = delay
		port1.connection = self
		port2.connection = self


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

		if value < 1:
			raise ValueError("Delay must be a positive integer.")
		
		self._delay = value

	
	@property
	def ports(self) -> tuple[Port, Port]:
		"""Get the ports involved in the connection."""
		return self._ports


	@ports.setter
	def ports(self, value: tuple[Port, Port]) -> None:
		"""Set the ports involved in the connection."""
		port1, port2 = value
		self.disconnect()
		self._ports = value
		port1.connection = self
		port2.connection = self


	def __contains__(self, port: Port):
		"""
		Checks if a port is part of the connection.
	
		Args:
			port: The port to check.

		Returns:
			bool: True if the port is part of the connection, False otherwise.
		"""
		
		return port in self._ports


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
	

	def is_connected_to(self, port: Port) -> bool:
		"""
		Checks if the connection is connected to the specified port.

		Args:
			port: The port to check.

		Returns:
			bool: True if the connection is connected to the port, False otherwise.
		"""

		return port.connection is self and any(port is candidate for candidate in self._ports)


	def disconnect(self) -> None:
		"""
		Disconnects both ports in the connection.
		"""
		for port in self.ports:
			if port.connection is self:
				port.connection = None


	def __del__(self):
		"""Remove connection"""

		self.disconnect()
