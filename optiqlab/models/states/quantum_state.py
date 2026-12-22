# This Source Code Form is subject to the terms of the Mozilla Public License, v. 2.0. 
# If a copy of the MPL was not distributed with this file, you can obtain one at https://mozilla.org/MPL/2.0/.

from __future__ import annotations

from random import choices

from sympy import Expr, Matrix, simplify

CellType = Expr | int | float | complex


class QuantumState:
	_basis: 		list[str]
	_amplitudes: 	Matrix

	def __init__(
		self,
		basis: 		list[str],
		amplitudes: list[CellType] | Matrix,
	):
		if not basis:
			raise ValueError("Basis cannot be empty.")

		if not amplitudes:
			raise ValueError("Amplitudes cannot be empty.")

		if len(basis) != len(set(basis)):
			raise ValueError("Basis states must be unique.")

		self._amplitudes = Matrix(amplitudes)

		# Vertical to Horizontal if necessary
		if self._amplitudes.rows == 1:
			self._amplitudes = self._amplitudes.T


		if self._amplitudes.cols != 1 \
			or len(basis) != self._amplitudes.rows \
			or len(basis) < 2:

			raise ValueError(
				"Invalid basis or amplitudes: The number of basis states must "
				"match the number of amplitudes."
			)

		norm = self._amplitudes.norm()

		if norm.is_zero is True:
			raise ValueError("Amplitudes cannot all be zero.")
		
		self._amplitudes = self._amplitudes.normalized()
		self._basis = basis


	@property
	def basis(self) -> list[str]:
		return self._basis


	@property
	def amplitudes(self) -> Matrix:
		return self._amplitudes


	def apply_operator(
		self,
		operator: Matrix | list[list[CellType]],
	) -> QuantumState:
		"""Apply an operator matrix to this state and normalize the result."""
		operator_matrix = Matrix(operator)
		expected_shape = (len(self._basis), len(self._basis))

		if operator_matrix.shape != expected_shape:
			raise ValueError(
				f"Operator must have shape {expected_shape}, got {operator_matrix.shape}."
			)

		return QuantumState(self._basis, operator_matrix * self._amplitudes)


	def tensor_product(self, other: QuantumState) -> QuantumState:
		"""Compute the tensor product of this state with another state."""
		new_basis = [f"{b1}{b2}" for b1 in self._basis for b2 in other._basis]
		new_amplitudes = Matrix(
			[a1 * a2 for a1 in self._amplitudes for a2 in other._amplitudes]
		)
		return QuantumState(new_basis, new_amplitudes)


	def probabilities(self) -> Matrix:
		"""Return the probability of measuring each basis state."""
		return Matrix(
			[simplify(amplitude.conjugate() * amplitude) for amplitude in self._amplitudes]
		)


	def measure(self) -> str:
		"""Randomly return a basis state according to its probability."""
		probabilities = [float(probability) for probability in self.probabilities()]
		index = choices(range(len(probabilities)), weights=probabilities)[0]
		return self._basis[index]
