# This Source Code Form is subject to the terms of the Mozilla Public License, v. 2.0. 
# If a copy of the MPL was not distributed with this file, you can obtain one at https://mozilla.org/MPL/2.0/.

from __future__ import annotations

from dataclasses import dataclass

from sympy import Array


@dataclass
class QuantumState:
	_basis: 		list
	_amplitudes: 	Array


	@property
	def basis(self) -> list:
		return self._basis


	@property
	def amplitudes(self) -> Array:
		return self._amplitudes


	def __init__(self, basis:list[str], amplitudes:Array):
		self._basis			= basis
		self._amplitudes 	= amplitudes

	
	def __post_init__(self):
		if len(self._basis) == 0:
			raise ValueError("Basis cannot be empty.")
		
		if len(self._basis) != len(self._amplitudes):
			raise ValueError("Invalid basis or amplitudes: The number of basis states must match the number of amplitudes.")


	def apply_operator(self, operator: Array) -> QuantumState:
		"""Applies a quantum operator to the current state and returns the resulting state.
		
		Args:
			operator: The quantum operator to apply to the state.

		Returns:
			QuantumState: The resulting quantum state after applying the operator.
		"""

		new__amplitudes = operator @ self._amplitudes

		return QuantumState(basis=self._basis, amplitudes=new__amplitudes)


	def tensor_product(self, other: QuantumState) -> QuantumState:
		"""Computes the tensor product of the current quantum state with another quantum state.
		
		Args:
			other: The other quantum state to tensor with.

		Returns:
			QuantumState: The resulting quantum state after the tensor product.
		"""

		new__basis		= [f"{b1}{b2}" for b1 in self._basis for b2 in other._basis]
		new__amplitudes	= Array([a1 * a2 for a1 in self._amplitudes for a2 in other._amplitudes])

		return QuantumState(basis=new__basis, amplitudes=new__amplitudes)


	def probabilities(self) -> Array:
		"""Computes the probabilities of each _basis state in the current quantum state.
		
		Returns:
			Array: An array of probabilities corresponding to each _basis state.
		"""

		return Array([abs(amplitude)**2 for amplitude in self._amplitudes])


	def measure(self) -> str:
		"""Measures the quantum state and 
		randomly returns a _basis state according to the probabilities."""

		from random import choices

		probs	= self.probabilities()
		index 	= choices(range(len(probs)), weights=probs, k=1)[0]

		return self._basis[index]
	