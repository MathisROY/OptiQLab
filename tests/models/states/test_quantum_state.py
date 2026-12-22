# This Source Code Form is subject to the terms of the Mozilla Public License, v. 2.0. 
# If a copy of the MPL was not distributed with this file, you can obtain one at https://mozilla.org/MPL/2.0/.

import pytest
from sympy import I, Matrix, Rational, sqrt

from optiqlab.models import QuantumState


@pytest.fixture(scope="function")
def state_0():
	return QuantumState(["0","1"], [1,0])


@pytest.fixture(scope="function")
def state_1():
	return QuantumState(["0","1"], [0,1])


def test_default(state_0):
	assert state_0.basis		== ["0", "1"]
	assert state_0.amplitudes	== Matrix([1, 0])


def test_no_basis():
	with pytest.raises(ValueError, match="^Basis cannot be empty.$"):
		QuantumState([], [1, 0])


def test_no_amplitudes():
	with pytest.raises(ValueError, match="^Amplitudes cannot be empty.$"):
		QuantumState(["0", "1"], [])


def test_non_unique_basis():
	with pytest.raises(ValueError, match="^Basis states must be unique.$"):
		QuantumState(["0", "0"], [1, 0])


def test_amplitudes_are_normalized():
	state = QuantumState(["0", "1"], [1, 1])

	assert state.amplitudes == Matrix([sqrt(2) / 2, sqrt(2) / 2])


def test_amplitudes_are_zero():
	with pytest.raises(ValueError, match="^Amplitudes cannot all be zero.$"):
		QuantumState(["0", "1"], [0, 0])


def test_T_amplitudes():
	state = QuantumState(["0", "1"], [1, 0])

	assert state.amplitudes == Matrix([[1], [0]])

	state = QuantumState(["0", "1"], [[1], [0]])

	assert state.amplitudes == Matrix([[1], [0]])


def test_probabilities_use_complex_conjugates():
	state = QuantumState(["0", "1"], [1, I])

	assert state.probabilities() == Matrix([Rational(1, 2), Rational(1, 2)])


@pytest.mark.parametrize("basis, amplitudes", [
	(["0"], [1, 1]),
	(["0", "1"], [1]),
	(["0", "1"], [1, 0, 0])
])
def test_invalid_basis(basis, amplitudes):
	with pytest.raises(
		ValueError, 
		match=	"^Invalid basis or amplitudes: The number of basis states must "
				"match the number of amplitudes.$"
	):
		QuantumState(basis, amplitudes)


def test_empty_basis():
	with pytest.raises(ValueError, match="^Basis cannot be empty.$"):
		QuantumState([], [1])


def test_apply_operator(state_0):
	new_state = state_0.apply_operator([[0, 1], [1, 0]])

	assert new_state.basis		== ["0", "1"]
	assert new_state.amplitudes	== Matrix([0, 1])

	new_state = state_0.apply_operator(
		[[1 / sqrt(2), 1 / sqrt(2)], [1 / sqrt(2), -1 / sqrt(2)]]
	)

	assert new_state.basis		== ["0", "1"]
	assert new_state.amplitudes	== Matrix([sqrt(2) / 2, sqrt(2) / 2])


def test_invalid_operator(state_0):
	with pytest.raises(ValueError, match="^Operator must have shape"):
		state_0.apply_operator([[1, 0, 0], [0, 1, 0], [0, 0, 1]])


def test_tensor_product(state_0, state_1):
	new_state = state_0.tensor_product(state_1)

	assert new_state.basis		== ["00", "01", "10", "11"]
	assert new_state.amplitudes	== Matrix([0, 1, 0, 0])


def test_probabilities(state_0):
	probs = state_0.probabilities()

	assert probs == Matrix([1, 0])


def test_measure(state_0):
	result = state_0.measure()

	assert result in ["0", "1"]


def test_measure_probability(state_0):
	results = {"0": 0, "1": 0}
	
	for _ in range(1000):
		result = state_0.measure()
		results[result] += 1

	assert results["0"] > 0
	assert results["1"] == 0