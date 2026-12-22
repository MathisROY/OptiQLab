# This Source Code Form is subject to the terms of the Mozilla Public License, v. 2.0. 
# If a copy of the MPL was not distributed with this file, you can obtain one at https://mozilla.org/MPL/2.0/.

from __future__ import annotations

from dataclasses import dataclass
from random import Random

from optiqlab.models.components.component import Component
from optiqlab.models.states.photon_state import PhotonState
from optiqlab.models.states.quantum_state import CellType


@dataclass(frozen=True)
class MeasurementResult:
	outcome:		str
	probability:	CellType
	state:			PhotonState | None


class Measurement(Component):
	"""A basis measurement with customizable ports; destructive measurements consume the photon."""

	def __init__(
		self, 
		name:			str, 
		target:			str, 
		*, 
		destructive:	bool			= True,
		description:	str				= "", 
		uid:			str | None		= None, 
		ports:			set[str] | None	= None,
	) -> None:
		
		if not isinstance(target, str) or not target.strip():
			raise ValueError("Measurement target must be a nonempty name.")
		
		if not isinstance(destructive, bool):
			raise TypeError("destructive must be a bool.")

		super().__init__(
			name, ({"in"} if destructive else {"in", "out"}) if ports is None else ports,
			description=description, 
			uid=uid,
		)

		self.target = target
		self.destructive = destructive


	def measure(self, state: PhotonState, *, rng: Random | None = None) -> MeasurementResult:
		outcome, collapsed, probability = state.measure(
			self.target, rng if rng is not None else Random(),
		)

		return MeasurementResult(outcome, probability, None if self.destructive else collapsed)


	def to_dict(self) -> dict:
		return {
			**super().to_dict(), 
			"type":			"measurement",
			"target":		self.target, 
			"destructive":	self.destructive,
		}


	@classmethod
	def from_dict(cls, data: dict) -> Measurement:
		return cls(
			data["name"], 
			data["target"], 
			destructive=data["destructive"],
			description=data["description"], 
			uid=data["uid"], 
			ports=set(data["ports"]),
		)
