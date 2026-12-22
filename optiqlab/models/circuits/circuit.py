# This Source Code Form is subject to the terms of the Mozilla Public License, v. 2.0. 
# If a copy of the MPL was not distributed with this file, you can obtain one at https://mozilla.org/MPL/2.0/.

from __future__ import annotations

from dataclasses import dataclass, field
from uuid import UUID

from optiqlab.models.components.component import Component
from optiqlab.models.connections.connection import Connection
from optiqlab.models.ports.port import Port


@dataclass()
class Circuit:
	"""Base class for all Circuit."""

	components:		dict[UUID, Component]	= field(default_factory=dict)
	connections:	list[Connection] 		= field(default_factory=list)


	def add_component(self, component: Component):
		self.components[component.uid] = component


	def add_connection(
		self, connection: Connection | Port, port2: Port | None = None,
	) -> Connection:
		"""Add a connection or create one between two ports, adding their components."""

		if isinstance(connection, Connection):
			if port2 is not None:
				raise TypeError("A second port cannot be supplied with a connection.")
			if not connection.exist():
				raise ValueError("Cannot add a disconnected connection.")
			port1, port2 = connection.ports

		elif isinstance(connection, Port):
			port1 = connection
			if port2 is None:
				raise TypeError("Two ports must be supplied when not providing a connection.")
		else:
			raise TypeError("Provide a connection or two ports.")

		for port in (port1, port2):
			if self.get_connection(port) is not None:
				raise ValueError(f"Port {port.name} is already connected.")

		# Add components to the circuit, ensuring no duplicate UIDs with different instances
		components = self.components.copy()

		for port in (port1, port2):
			component = port.component
			existing = components.get(component.uid)

			if existing is not None and existing is not component:
				raise ValueError(f"A different component with UID {component.uid} already exists.")
			
			components[component.uid] = component

		if isinstance(connection, Port):
			connection = Connection(port1, port2)

		for port in (port1, port2):
			self.add_component(port.component)

		self.connections.append(connection)

		return connection


	def get_component(self, uid: UUID) -> Component | None:
		return self.components.get(uid)


	def get_connection(self, index: int | Port) -> Connection | None:
		if isinstance(index, Port):
			return next(
				(connection for connection in self.connections
				if any(port is index for port in connection.ports)),
				None,
			)
		if 0 <= index < len(self.connections):
			return self.connections[index]
		return None
	

	def remove_component(self, uid: UUID):
		if uid in self.components.keys():
			del self.components[uid]
	

	def remove_connection(self, index: int | Connection):
		if isinstance(index, Connection):
			for position, connection in enumerate(self.connections):
				if connection is index:
					del self.connections[position]
					break
			return
		if 0 <= index < len(self.connections):
			del self.connections[index]


	def to_dict(self) -> dict:
		return {
			"components": {
				uid: component.to_dict()
				for uid, component in self.components.items()
			},
			"connections":	[connection.to_dict()		for connection in self.connections]
		}


	@classmethod
	def from_dict(cls, data: dict) -> Circuit:
		"""Builds a circuit from the output of `to_dict`.

		Args:Z
			data: Dict with "components" and "connections"; other keys default when missing.

		Returns:
			The circuit.
		"""

		circuit = cls()
		circuit.components = {
			uid: Component.from_dict(component)
			for uid, component in data.get("components", {}).items()
		}
		circuit.connections = [
			Connection.from_dict(connection, circuit)
			for connection in data.get("connections", [])
		]
		return circuit