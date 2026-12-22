# This Source Code Form is subject to the terms of the Mozilla Public License, v. 2.0. 
# If a copy of the MPL was not distributed with this file, you can obtain one at https://mozilla.org/MPL/2.0/.

from __future__ import annotations

from sympy import Matrix, eye, simplify

from optiqlab.models.components.component import Component
from optiqlab.models.states.photon_state import PhotonState
from optiqlab.models.states.quantum_state import CellType


class Gate(Component):
	"""A unitary transformation with customizable port names (default: in and out)."""

	def __init__(
		self, 
		name: 			str, 
		targets:		list[str], 
		operator:		Matrix | list[list[CellType]],
		description:	str 							= "", 
		uid:			str | None						= None, 
		*, 
		ports:			set[str] | None					= None,
	) -> None:

		super().__init__(
			name, {"in", "out"} if ports is None else ports, description=description, uid=uid,
		)

		if isinstance(targets, str) or \
		not targets or \
		any(not isinstance(target, str) or not target.strip() for target in targets) or \
		len(set(targets)) != len(targets):
			raise ValueError("Targets must be nonempty unique names.")
		
		matrix = Matrix(operator)

		if matrix.rows == 0 or matrix.rows != matrix.cols:
			raise ValueError("Gate operator must be a nonempty square matrix.")
		
		difference = matrix.conjugate().T * matrix - eye(matrix.rows)

		for entry in difference:

			value = simplify(entry)

			if value.is_zero is True:
				continue

			if value.is_number and value.is_finite and abs(complex(value)) <= 1e-12:
				continue

			raise ValueError("Gate operator must be unitary.")
		
		self.targets = tuple(targets)
		self._operator = matrix


	@property
	def operator(self) -> Matrix:
		return self._operator.copy()


	def apply(self, state: PhotonState) -> PhotonState:
		return state._apply(self.targets, self._operator)


	def to_dict(self) -> dict:
		return {
			**super().to_dict(), 
			"type":		"gate",
			"targets":	self.targets, 
			"operator":	self._operator.tolist(),
		}


	@classmethod
	def from_dict(cls, data: dict) -> Gate:
		return cls(
			data["name"], 
			data["targets"], 
			data["operator"],
			description=data["description"], 
			uid=data["uid"], 
			ports=set(data["ports"]),
		)
