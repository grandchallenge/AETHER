"""Fixed conditional goals: no deep analytic hypotheses are silently discharged."""
H4="""set_option warningAsError true
set_option maxHeartbeats 200000
theorem erdos4_finite_exclusion {α : Type} [LE α] [LT α]
    (scale gap : Nat → α) (q : Nat → Nat) (T : Nat)
    (htrans : ∀ {a b c : α}, a ≤ b → b < c → a < c)
    (hmono : ∀ a b : Nat, T ≤ a → a ≤ b → scale a ≤ scale b)
    (hq : ∀ n : Nat, n ≤ q n)
    (hsource : ∀ N : Nat, ∃ n : Nat, N ≤ n ∧ scale (q n) < gap n)
    (F : List Nat) :
    ∃ n, n ∉ F ∧ T ≤ n ∧ scale n < gap n :=
"""
H6="""set_option warningAsError true
set_option maxHeartbeats 200000
theorem erdos6_isolated_four (p : Nat → Nat)
    (hinc : ∀ a b : Nat, a < b → p a < p b)
    (hblocks : ∀ N : Nat, ∃ a b c d : Nat,
      p N < p a ∧ a < b ∧ b < c ∧ c < d ∧
      (∀ k : Nat, ¬ (p a < p k ∧ p k < p b)) ∧
      (∀ k : Nat, ¬ (p b < p k ∧ p k < p c)) ∧
      (∀ k : Nat, ¬ (p c < p k ∧ p k < p d)) ∧
      p b - p a < p c - p b ∧ p c - p b < p d - p c) :
    ∀ N : Nat, ∃ n : Nat, N < n ∧
      p (n+1) - p n < p (n+2) - p (n+1) ∧
      p (n+2) - p (n+1) < p (n+3) - p (n+2) :=
"""
HEADERS={4:H4,6:H6}
NAMES={4:"erdos4_finite_exclusion",6:"erdos6_isolated_four"}
NEGATIVE={4:H4.replace("n ≤ q n","q n ≤ n"),
          6:H6.replace("(∀ k : Nat, ¬ (p a < p k ∧ p k < p b))","True")}
