# Before you deploy this on real students — a checklist

This system processes video of real people, some of it involving face
recognition and behavior flagging that could affect a student's academic
record. Treat it with the same seriousness as any other surveillance system.
Sort these out with your college administration **before** any real exam
deployment — not after.

- [ ] **Get institutional approval.** This should be a sanctioned pilot with
      sign-off from your department/exam cell, not a side project quietly
      running in a live exam hall.
- [ ] **Written policy for students.** Students should know, in advance, that
      CCTV + AI analysis is in use during exams, what it detects, and how
      flagged incidents are handled/appealed.
- [ ] **Human-in-the-loop, always.** This system should *flag for review*,
      never auto-punish. A human invigilator/committee makes the final call
      on any flagged incident.
- [ ] **Data retention limits.** Decide how long snapshots/footage are kept
      and who can access them. Don't keep it indefinitely by default.
- [ ] **False positive rate matters more than you think.** A student wrongly
      accused of cheating based on a bad bounding-box heuristic is a serious
      harm. Pilot extensively on non-graded mock exams first.
- [ ] **Face recognition is a separate, higher-stakes feature.** If you add
      it (per Phase 3), that's biometric data in most jurisdictions — check
      your local data protection law/college IT policy specifically before
      turning it on.
- [ ] **Secure the event log and snapshots.** They contain images of students
      in a monitoring context — restrict access, don't commit them to a
      public git repo (see `.gitignore`).
