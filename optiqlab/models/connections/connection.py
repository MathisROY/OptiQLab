# This Source Code Form is subject to the terms of the Mozilla Public License, v. 2.0. 
# If a copy of the MPL was not distributed with this file, you can obtain one at https://mozilla.org/MPL/2.0/.

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
	from optiqlab.models.circuits.circuit import Circuit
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
		self.disconnect()
		self._ports = value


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

		return port in self._ports


	def disconnect(self) -> None:
		"""
		Disconnects both ports in the connection.
		"""
		self._ports = (None, None)


	def exist(self) -> bool:
		"""
		Checks if the connection exists, i.e., both ports and their components are not None.

		Returns:
			bool: True if the connection exists, False otherwise.
		"""
		return (
			self._ports[0] is not None and
			self._ports[1] is not None and
			self._ports[0].component is not None and
			self._ports[1].component is not None
		)
	

	def to_dict(self) -> dict:
		"""
		Returns a dictionary representation of the connection.

		Returns:
			dict: Dictionary with "ports" and "delay".
		"""

		if not self.exist():
			return {}
		
		return {
			"components":	[port.component.uid	for port in self._ports],
			"ports":		[port.name			for port in self._ports],
			"delay":		self._delay
		}
	

	@classmethod
	def from_dict(cls, data: dict, env: Circuit) -> Connection:
		"""Builds a connection from the output of `to_dict`."""

		ports = []
		for uid, name in zip(data["components"], data["ports"]):  # noqa: B905
			component = env.get_component(uid)
			if component is None:
				raise ValueError(f"Component {uid} not found in circuit.")
			if name not in component.ports:
				raise ValueError(f"Port {name} not found in component {uid}.")
			
			ports.append(component.ports[name])

		port1, port2 = ports

		return cls(port1, port2, delay=data.get("delay"))
