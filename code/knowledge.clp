; One snapshot per reset. Inputs are validated by run.py.
(deftemplate snapshot
  (slot potassium) (slot egfr) (slot illness) (slot specimen)
  (slot reconciliation) (multislot medications))
(deftemplate finding (slot name))
(deftemplate candidate (slot rank) (slot label))
(deftemplate decision (slot rank) (slot label))

(defrule k-missing
  (declare (salience 30))
  (snapshot (potassium unknown))
  =>
  (assert (finding (name k-missing))))

(defrule k-below
  (declare (salience 30))
  (snapshot (potassium ?v&:(numberp ?v)&:(< ?v 5.5)))
  =>
  (assert (finding (name k-below))))

(defrule k-mild
  (declare (salience 30))
  (snapshot (potassium ?v&:(numberp ?v)&:(>= ?v 5.5)&:(< ?v 6.0)))
  =>
  (assert (finding (name k-mild))))

(defrule k-moderate
  (declare (salience 30))
  (snapshot (potassium ?v&:(numberp ?v)&:(>= ?v 6.0)&:(< ?v 6.5)))
  =>
  (assert (finding (name k-moderate))))

(defrule k-severe
  (declare (salience 30))
  (snapshot (potassium ?v&:(numberp ?v)&:(>= ?v 6.5)))
  =>
  (assert (finding (name k-severe))))

(defrule low-egfr
  (declare (salience 30))
  (snapshot (egfr ?v&:(numberp ?v)&:(< ?v 30)))
  =>
  (assert (finding (name low-egfr))))

(defrule egfr-missing
  (declare (salience 30))
  (snapshot (egfr unknown))
  =>
  (assert (finding (name egfr-missing))))

(defrule acute-illness
  (declare (salience 30))
  (snapshot (illness yes))
  =>
  (assert (finding (name acute-illness))))

(defrule illness-unknown
  (declare (salience 30))
  (snapshot (illness unknown))
  =>
  (assert (finding (name illness-unknown))))

(defrule hemolysis
  (declare (salience 30))
  (snapshot (specimen hemolyzed))
  =>
  (assert (finding (name hemolysis))))

(defrule quality-unknown
  (declare (salience 30))
  (snapshot (specimen unknown))
  =>
  (assert (finding (name quality-unknown))))

(defrule partial-list
  (declare (salience 30))
  (snapshot (reconciliation partial))
  =>
  (assert (finding (name partial-list))))

(defrule acei
  (declare (salience 30))
  (snapshot (medications $? acei $?))
  =>
  (assert (finding (name acei))))

(defrule arb
  (declare (salience 30))
  (snapshot (medications $? arb $?))
  =>
  (assert (finding (name arb))))

(defrule k-sparing
  (declare (salience 30))
  (snapshot (medications $? k-sparing $?))
  =>
  (assert (finding (name k-sparing))))

(defrule k-supplement
  (declare (salience 30))
  (snapshot (medications $? k-supplement $?))
  =>
  (assert (finding (name k-supplement))))

(defrule ras-from-acei
  (declare (salience 20))
  (finding (name acei))
  =>
  (assert (finding (name ras-exposure))))

(defrule ras-from-arb
  (declare (salience 20))
  (finding (name arb))
  =>
  (assert (finding (name ras-exposure))))

(defrule combined-exposure
  (declare (salience 15))
  (finding (name ras-exposure))
  (finding (name k-sparing|k-supplement))
  =>
  (assert (finding (name combined-exposure))))

(defrule default-disposition
  (declare (salience 5))
  (snapshot)
  =>
  (assert (candidate (rank 0) (label no-k-alert))))

(defrule review-incomplete
  (declare (salience 5))
  (finding (name k-missing))
  =>
  (assert (candidate (rank 20) (label missing-result))))

(defrule review-quality
  (declare (salience 5))
  (finding (name hemolysis))
  =>
  (assert (candidate (rank 25) (label verify-specimen))))

(defrule review-exposure
  (declare (salience 5))
  (finding (name low-egfr))
  (finding (name combined-exposure))
  =>
  (assert (candidate (rank 10) (label monitoring-review))))

(defrule review-mild
  (declare (salience 5))
  (finding (name k-mild))
  =>
  (assert (candidate (rank 30) (label elevated-review))))

(defrule review-moderate
  (declare (salience 5))
  (finding (name k-moderate))
  =>
  (assert (candidate (rank 40) (label priority-review))))

(defrule review-unwell
  (declare (salience 5))
  (finding (name k-mild|k-moderate))
  (finding (name acute-illness))
  =>
  (assert (candidate (rank 50) (label urgent-review))))

(defrule review-severe
  (declare (salience 5))
  (finding (name k-severe))
  =>
  (assert (candidate (rank 60) (label severe-review))))

(defrule select-disposition
  (declare (salience -10))
  (candidate (rank ?r) (label ?label))
  (not (candidate (rank ?higher&:(> ?higher ?r))))
  (not (decision))
  =>
  (assert (decision (rank ?r) (label ?label))))
