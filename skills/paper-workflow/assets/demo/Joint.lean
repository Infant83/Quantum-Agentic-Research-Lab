import Std

-- One shared sample: j pass both tests, a only A, b only B, d neither.
-- The proof assumes these counts. It does not verify selection or data entry.
theorem joint_floor (j a b d x y k : Nat) :
    x ≤ j + a → y ≤ j + b → j + a + b + d + k ≤ x + y → k ≤ j := by
  omega

theorem ten_units (j a b d : Nat) :
    j + a + b + d = 10 → 9 ≤ j + a → 8 ≤ j + b → 7 ≤ j := by
  intro total ha hb
  exact joint_floor j a b d 9 8 7 ha hb (by omega)

-- The table (7, 2, 1, 0) meets the assumptions but rules out a bound of 8.
theorem sharp_case :
    7 + 2 + 1 + 0 = 10 ∧ 9 ≤ 7 + 2 ∧ 8 ≤ 7 + 1 ∧ ¬ (8 ≤ 7) := by
  decide

-- Dropping the B premise permits the table (6, 3, 1, 0).
theorem missing_b :
    6 + 3 + 1 + 0 = 10 ∧ 9 ≤ 6 + 3 ∧ ¬ (8 ≤ 6 + 1) ∧ ¬ (7 ≤ 6) := by
  decide

#print axioms joint_floor
#print axioms ten_units
#print axioms sharp_case
#print axioms missing_b
