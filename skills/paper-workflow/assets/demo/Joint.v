From Stdlib Require Import Lia.

(* One shared sample: j pass both tests, a only A, b only B, d neither.
   The proof assumes these counts. It does not verify selection or data entry. *)
Theorem joint_floor (j a b d x y k : nat) :
  x <= j + a -> y <= j + b -> j + a + b + d + k <= x + y -> k <= j.
Proof. intros. lia. Qed.

Theorem ten_units (j a b d : nat) :
  j + a + b + d = 10 -> 9 <= j + a -> 8 <= j + b -> 7 <= j.
Proof.
  intros total ha hb.
  apply (joint_floor j a b d 9 8 7 ha hb).
  lia.
Qed.

(* The table (7, 2, 1, 0) meets the assumptions but rules out a bound of 8. *)
Theorem sharp_case :
  7 + 2 + 1 + 0 = 10 /\ 9 <= 7 + 2 /\ 8 <= 7 + 1 /\ ~ (8 <= 7).
Proof. repeat split; lia. Qed.

(* Dropping the B premise permits the table (6, 3, 1, 0). *)
Theorem missing_b :
  6 + 3 + 1 + 0 = 10 /\ 9 <= 6 + 3 /\ ~ (8 <= 6 + 1) /\ ~ (7 <= 6).
Proof. repeat split; lia. Qed.

Definition audited_proofs := (joint_floor, ten_units, sharp_case, missing_b).
Print Assumptions audited_proofs.
