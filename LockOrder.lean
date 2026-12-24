-- Định lý 5 (T4), mục 4.6: xin khóa theo thứ tự cố định thì không bế tắc

variable {P R : Type} [DecidableEq P] [DecidableEq R]

-- Phần 1. Mô hình hệ khóa
structure State (P R : Type) where
  owner   : R → Option P
  waiting : P → Option R

def init : State P R := ⟨fun _ => none, fun _ => none⟩

inductive Step (rank : R → Nat) : State P R → State P R → Prop
  | request (s : State P R) (p : P) (r : R)
      (idle : s.waiting p = none)
      (ordered : ∀ r', s.owner r' = some p → rank r' < rank r) :
      Step rank s { s with waiting := fun q => if q = p then some r else s.waiting q }
  | grant (s : State P R) (p : P) (r : R)
      (want : s.waiting p = some r) (free : s.owner r = none) :
      Step rank s { owner := fun x => if x = r then some p else s.owner x,
                    waiting := fun q => if q = p then none else s.waiting q }
  | release (s : State P R) (p : P) (r : R)
      (held : s.owner r = some p) (idle : s.waiting p = none) :
      Step rank s { s with owner := fun x => if x = r then none else s.owner x }

inductive Reachable (rank : R → Nat) : State P R → Prop
  | start : Reachable rank init
  | next {s t : State P R} : Reachable rank s → Step rank s t → Reachable rank t

-- Phần 2. Định nghĩa bất biến thứ tự và bế tắc
def Ordered (rank : R → Nat) (s : State P R) : Prop :=
  ∀ p r r', s.waiting p = some r → s.owner r' = some p → rank r' < rank r

def Deadlocked (s : State P R) : Prop :=
  ∃ D : List P, D ≠ [] ∧
    ∀ p ∈ D, ∃ r, s.waiting p = some r ∧ ∃ q ∈ D, s.owner r = some q

-- Phần 3. Bước một: bất biến thứ tự luôn đúng
theorem ordered_of_reachable {rank : R → Nat} {s : State P R}
    (h : Reachable rank s) : Ordered rank s := by
  induction h with
  | start => intro p r r' hw _; simp [init] at hw
  | next _ st ih =>
    cases st with
    | request p r idle ord =>
      intro q x x' hw ho
      by_cases hq : q = p
      · subst hq
        simp at hw
        subst hw
        exact ord x' ho
      · simp [hq] at hw
        exact ih q x x' hw ho
    | grant p r want free =>
      intro q x x' hw ho
      by_cases hq : q = p
      · simp [hq] at hw
      · simp [hq] at hw
        by_cases hx : x' = r
        · simp [hx] at ho
          exact absurd ho.symm hq
        · simp [hx] at ho
          exact ih q x x' hw ho
    | release p r held idle =>
      intro q x x' hw ho
      by_cases hx : x' = r
      · simp [hx] at ho
      · simp [hx] at ho
        exact ih q x x' hw ho

-- Phần 4. Bước hai: bất biến thứ tự loại trừ bế tắc
omit [DecidableEq P] [DecidableEq R] in
theorem waiting_bounded (rank : R → Nat) (s : State P R) (D : List P) :
    ∃ N, ∀ p ∈ D, ∀ r, s.waiting p = some r → rank r < N := by
  induction D with
  | nil => exact ⟨0, by simp⟩
  | cons a D ih =>
    obtain ⟨N, hN⟩ := ih
    cases ha : s.waiting a with
    | none =>
      refine ⟨N, fun p hp r hr => ?_⟩
      rcases List.mem_cons.mp hp with h | h
      · subst h; simp [ha] at hr
      · exact hN p h r hr
    | some x =>
      refine ⟨N + rank x + 1, fun p hp r hr => ?_⟩
      rcases List.mem_cons.mp hp with h | h
      · subst h
        rw [ha] at hr
        cases hr
        omega
      · have := hN p h r hr
        omega

omit [DecidableEq P] [DecidableEq R] in
theorem not_deadlocked_of_ordered {rank : R → Nat} {s : State P R}
    (ho : Ordered rank s) : ¬ Deadlocked s := by
  rintro ⟨D, hne, hD⟩
  obtain ⟨N, hN⟩ := waiting_bounded rank s D
  have climb : ∀ n, ∃ p ∈ D, ∃ r, s.waiting p = some r ∧ n ≤ rank r := by
    intro n
    induction n with
    | zero =>
      obtain ⟨p, hp⟩ := List.exists_mem_of_ne_nil D hne
      obtain ⟨r, hr, _⟩ := hD p hp
      exact ⟨p, hp, r, hr, Nat.zero_le _⟩
    | succ n ih =>
      obtain ⟨p, hp, r, hr, hn⟩ := ih
      obtain ⟨r₁, hr₁, q, hq, hown⟩ := hD p hp
      rw [hr] at hr₁
      cases hr₁
      obtain ⟨r₂, hr₂, _⟩ := hD q hq
      have := ho q r₂ r hr₂ hown
      exact ⟨q, hq, r₂, hr₂, by omega⟩
  obtain ⟨p, hp, r, hr, hn⟩ := climb N
  have := hN p hp r hr
  omega

-- Phần 5. Định lý chính
theorem no_deadlock {rank : R → Nat} {s : State P R}
    (h : Reachable rank s) : ¬ Deadlocked s :=
  not_deadlocked_of_ordered (ordered_of_reachable h)

-- Phần 6. Kiểm tra tiên đề
#print axioms no_deadlock
