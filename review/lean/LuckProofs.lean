/-
Machine-checked versions of the finite-space theorems in proofs.tex of "Luck".

Build from review/lean:   lake exe cache get && lake build

`X` is a finite set of outcomes and `p : X → ℝ` gives each one's probability.
The definitions follow introduction.tex: `Om p x` is |Ω(x)|, `om p x` is |ω(x)|,
and `L p x = |Ω(x)| + |ω(x)|/2`.
-/
import Mathlib

open Finset

namespace Luck

variable {X : Type*} [Fintype X]

/-- |Ω(x)|: the probability of an outcome more probable than `x`. -/
noncomputable def Om (p : X → ℝ) (x : X) : ℝ := ∑ y, if p x < p y then p y else 0

/-- |ω(x)|: the probability of an outcome exactly as probable as `x`. -/
noncomputable def om (p : X → ℝ) (x : X) : ℝ := ∑ y, if p y = p x then p y else 0

/-- Luck. -/
noncomputable def L (p : X → ℝ) (x : X) : ℝ := Om p x + om p x / 2

/-- The weight luck gives to `y` when scoring `x`: 1 if more probable, 1/2 if tied. -/
noncomputable def w (p : X → ℝ) (x y : X) : ℝ :=
  (if p x < p y then 1 else 0) + (if p y = p x then 1 / 2 else 0)

/-- The tie indicator. -/
noncomputable def e (p : X → ℝ) (x y : X) : ℝ := if p y = p x then 1 else 0

theorem L_eq (p : X → ℝ) (x : X) : L p x = ∑ y, p y * w p x y := by
  unfold L Om om w
  rw [Finset.sum_div, ← Finset.sum_add_distrib]
  refine Finset.sum_congr rfl fun y _ => ?_
  split_ifs <;> ring

theorem om_eq (p : X → ℝ) (x : X) : om p x = ∑ y, p y * e p x y := by
  unfold om e
  refine Finset.sum_congr rfl fun y _ => ?_
  split_ifs <;> ring

theorem Om_nonneg (p : X → ℝ) (hp : ∀ x, 0 ≤ p x) (x : X) : 0 ≤ Om p x := by
  unfold Om
  refine Finset.sum_nonneg fun y _ => ?_
  split_ifs
  · exact hp y
  · exact le_refl 0

theorem om_nonneg (p : X → ℝ) (hp : ∀ x, 0 ≤ p x) (x : X) : 0 ≤ om p x := by
  unfold om
  refine Finset.sum_nonneg fun y _ => ?_
  split_ifs
  · exact hp y
  · exact le_refl 0

/-- Ω(x) and ω(x) are disjoint parts of the space. -/
theorem Om_add_om_le (p : X → ℝ) (hp : ∀ x, 0 ≤ p x) (h1 : ∑ x, p x = 1) (x : X) :
    Om p x + om p x ≤ 1 := by
  unfold Om om
  rw [← Finset.sum_add_distrib, ← h1]
  refine Finset.sum_le_sum fun y _ => ?_
  have := hp y
  split_ifs with h h' <;> linarith

/-- proofs.tex, theorem "Range of Luck". -/
theorem range (p : X → ℝ) (hp : ∀ x, 0 ≤ p x) (h1 : ∑ x, p x = 1) (x : X) :
    0 ≤ L p x ∧ L p x ≤ 1 := by
  have h := Om_add_om_le p hp h1 x
  have hO := Om_nonneg p hp x
  have ho := om_nonneg p hp x
  unfold L
  constructor <;> linarith

/-- proofs.tex, theorem "Lucky values", with ε = 1 - L(x). -/
theorem lucky (p : X → ℝ) (hp : ∀ x, 0 ≤ p x) (h1 : ∑ x, p x = 1) (x : X) :
    om p x ≤ 2 * (1 - L p x) ∧ 1 - 2 * (1 - L p x) ≤ Om p x := by
  have h := Om_add_om_le p hp h1 x
  unfold L
  constructor <;> linarith

/-- proofs.tex, theorem "Unlucky values", with ε = L(x). -/
theorem unlucky (p : X → ℝ) (hp : ∀ x, 0 ≤ p x) (x : X) :
    om p x ≤ 2 * L p x ∧ Om p x + om p x ≤ 2 * L p x := by
  have hO := Om_nonneg p hp x
  have ho := om_nonneg p hp x
  unfold L
  constructor <;> linarith

omit [Fintype X] in
theorem w_add_w (p : X → ℝ) (x y : X) : w p x y + w p y x = 1 := by
  unfold w
  rcases lt_trichotomy (p x) (p y) with h | h | h
  · have h1 : ¬ p y < p x := not_lt.mpr h.le
    have h2 : p y ≠ p x := h.ne'
    have h3 : p x ≠ p y := h.ne
    simp [h, h1, h2, h3]
  · simp [h]; norm_num
  · have h1 : ¬ p x < p y := not_lt.mpr h.le
    have h2 : p y ≠ p x := h.ne
    have h3 : p x ≠ p y := h.ne'
    simp [h, h1, h2, h3]

/-- proofs.tex, theorem "On average, luck is always 50:50".
No sign condition on `p` is needed, only that it sums to 1. -/
theorem expected_luck (p : X → ℝ) (h1 : ∑ x, p x = 1) : ∑ x, p x * L p x = 1 / 2 := by
  have hT : ∑ x, p x * L p x = ∑ x, ∑ y, p x * p y * w p x y := by
    refine Finset.sum_congr rfl fun x _ => ?_
    rw [L_eq, Finset.mul_sum]
    refine Finset.sum_congr rfl fun y _ => ?_
    ring
  have hswap : ∑ x, ∑ y, p x * p y * w p x y = ∑ x, ∑ y, p x * p y * w p y x := by
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun x _ => Finset.sum_congr rfl fun y _ => ?_
    ring
  have hsum : (∑ x, ∑ y, p x * p y * w p x y) + (∑ x, ∑ y, p x * p y * w p y x) = 1 := by
    rw [← Finset.sum_add_distrib]
    have : ∀ x, (∑ y, p x * p y * w p x y) + (∑ y, p x * p y * w p y x) = p x := by
      intro x
      rw [← Finset.sum_add_distrib]
      have : ∀ y, p x * p y * w p x y + p x * p y * w p y x = p x * p y := by
        intro y
        have := w_add_w p x y
        calc p x * p y * w p x y + p x * p y * w p y x
            = p x * p y * (w p x y + w p y x) := by ring
          _ = p x * p y := by rw [this]; ring
      simp only [this]
      rw [← Finset.mul_sum, h1, mul_one]
    simp only [this]
    exact h1
  rw [hT]
  linarith

omit [Fintype X] in
/-- The pointwise identity behind the second moment: for any three outcomes, the three
ways of choosing which one is scored add up to 1, less 1/12 for each tie pattern. -/
theorem triple (p : X → ℝ) (x y z : X) :
    w p x y * w p x z + w p y x * w p y z + w p z x * w p z y
      + (e p x y * e p x z + e p y x * e p y z + e p z x * e p z y) / 12 = 1 := by
  unfold w e
  rcases lt_trichotomy (p x) (p y) with hxy | hxy | hxy <;>
  rcases lt_trichotomy (p x) (p z) with hxz | hxz | hxz <;>
  rcases lt_trichotomy (p y) (p z) with hyz | hyz | hyz <;>
  first
  | (exfalso; linarith)
  | (simp only [hxy, hxz, hyz, hxy.ne, hxy.ne', hxz.ne, hxz.ne', hyz.ne, hyz.ne',
      not_lt.mpr hxy.le, not_lt.mpr hxz.le, not_lt.mpr hyz.le, ite_true, ite_false]
     norm_num)
  | (simp_all [ne_of_lt, ne_of_gt, not_lt_of_gt]; norm_num)
  | (simp_all [ne_of_lt, ne_of_gt, not_lt_of_gt])

/-- Sums over three outcomes do not depend on which is named first. -/
theorem rot (f : X → X → X → ℝ) :
    ∑ x, ∑ y, ∑ z, f y x z = ∑ x, ∑ y, ∑ z, f x y z := by
  rw [Finset.sum_comm]

theorem rot' (f : X → X → X → ℝ) :
    ∑ x, ∑ y, ∑ z, f z x y = ∑ x, ∑ y, ∑ z, f x y z := by
  calc ∑ x, ∑ y, ∑ z, f z x y
      = ∑ x, ∑ z, ∑ y, f z x y := by
        refine Finset.sum_congr rfl fun x _ => Finset.sum_comm
    _ = ∑ z, ∑ x, ∑ y, f z x y := Finset.sum_comm
    _ = ∑ x, ∑ y, ∑ z, f x y z := rfl

/-- The second moment, exactly: E(L²) = 1/3 − E(|ω|²)/12.
This is proofs.tex's theorem "Moments" for p = 2 with its error term in closed form
(equation `midpointerror` with f = L²): the error is non-negative, and at most
max|ω|²/12 because E(|ω|²) ≤ max|ω|². -/
theorem second_moment (p : X → ℝ) (h1 : ∑ x, p x = 1) :
    ∑ x, p x * L p x ^ 2 = 1 / 3 - (∑ x, p x * om p x ^ 2) / 12 := by
  set A : X → X → X → ℝ := fun x y z => p x * p y * p z * (w p x y * w p x z) with hA
  set B : X → X → X → ℝ := fun x y z => p x * p y * p z * (e p x y * e p x z) with hB
  have hL : ∑ x, p x * L p x ^ 2 = ∑ x, ∑ y, ∑ z, A x y z := by
    refine Finset.sum_congr rfl fun x _ => ?_
    rw [L_eq, sq, Finset.sum_mul_sum, Finset.mul_sum]
    refine Finset.sum_congr rfl fun y _ => ?_
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun z _ => ?_
    simp only [hA]; ring
  have ho : ∑ x, p x * om p x ^ 2 = ∑ x, ∑ y, ∑ z, B x y z := by
    refine Finset.sum_congr rfl fun x _ => ?_
    rw [om_eq, sq, Finset.sum_mul_sum, Finset.mul_sum]
    refine Finset.sum_congr rfl fun y _ => ?_
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun z _ => ?_
    simp only [hB]; ring
  have hcube : ∑ x : X, ∑ y : X, ∑ z : X, p x * p y * p z = 1 := by
    have : ∀ x y : X, ∑ z, p x * p y * p z = p x * p y := by
      intro x y; rw [← Finset.mul_sum, h1, mul_one]
    simp only [this]
    have : ∀ x : X, ∑ y, p x * p y = p x := by
      intro x; rw [← Finset.mul_sum, h1, mul_one]
    simp only [this]
    exact h1
  have hpoint : ∀ x y z, A x y z + A y x z + A z x y
      + (B x y z + B y x z + B z x y) / 12 = p x * p y * p z := by
    intro x y z
    have := triple p x y z
    simp only [hA, hB]
    calc _ = p x * p y * p z * (w p x y * w p x z + w p y x * w p y z + w p z x * w p z y
              + (e p x y * e p x z + e p y x * e p y z + e p z x * e p z y) / 12) := by ring
      _ = p x * p y * p z := by rw [this, mul_one]
  have hsum : (∑ x, ∑ y, ∑ z, (A x y z + A y x z + A z x y
      + (B x y z + B y x z + B z x y) / 12)) = 1 := by
    simp only [hpoint]; exact hcube
  have hsplit : (∑ x, ∑ y, ∑ z, (A x y z + A y x z + A z x y
      + (B x y z + B y x z + B z x y) / 12))
      = 3 * (∑ x, ∑ y, ∑ z, A x y z) + 3 * (∑ x, ∑ y, ∑ z, B x y z) / 12 := by
    have hA1 := rot A
    have hA2 := rot' A
    have hB1 := rot B
    have hB2 := rot' B
    simp only [Finset.sum_add_distrib, ← Finset.sum_div]
    linarith
  rw [hL, ho]
  linarith

/-- proofs.tex, "From Computation": the "little algebra" between equation `compvar1`
and the variance of the estimate. -/
theorem variance_algebra (O o : ℝ) :
    O * (1 - O) - O * o + o * (1 - o) / 4 = (O + o / 2) * (1 - (O + o / 2)) - o / 4 := by
  ring

end Luck

/-! ### "Best of luck" is not unique: a counterexample

Three outcomes with probabilities 1/2, 1/4, 1/4.  Luck scores them 1/4, 3/4, 3/4.
The score 1/5, 4/5, 4/5 is also constant on ties and increasing as probability
decreases, also has mean exactly 1/2, and has a smaller second-moment error:
|1/3 − 17/50| = 1/150 against luck's 1/3 − 5/16 = 1/48. -/
namespace Counterexample

/-- probabilities -/
def p : Fin 3 → ℚ := ![1 / 2, 1 / 4, 1 / 4]
/-- luck, by the definition -/
def luck : Fin 3 → ℚ := ![1 / 4, 3 / 4, 3 / 4]
/-- the rival score -/
def G : Fin 3 → ℚ := ![1 / 5, 4 / 5, 4 / 5]

theorem luck_is_luck : ∀ x, luck x =
    (∑ y, if p x < p y then p y else 0) + (∑ y, if p y = p x then p y else 0) / 2 := by
  decide +kernel

theorem mean_luck : ∑ x, p x * luck x = 1 / 2 := by decide +kernel
theorem mean_G : ∑ x, p x * G x = 1 / 2 := by decide +kernel
theorem second_luck : 1 / 3 - ∑ x, p x * luck x ^ 2 = 1 / 48 := by decide +kernel
theorem second_G : 1 / 3 - ∑ x, p x * G x ^ 2 = -(1 / 150) := by decide +kernel

end Counterexample

-- Each prints only Lean's three standard axioms (propext, Classical.choice, Quot.sound);
-- an unfinished proof would show up here as an extra axiom.
#print axioms Luck.range
#print axioms Luck.lucky
#print axioms Luck.unlucky
#print axioms Luck.expected_luck
#print axioms Luck.second_moment
#print axioms Luck.variance_algebra
#print axioms Counterexample.luck_is_luck
#print axioms Counterexample.second_G
