// Client state derived purely from the event stream. Because every event is
// self describing and sequenced, a reconnecting client replays from its last
// seq rather than restarting the run.

type RunPhase =
  | "planning" | "working" | "waiting"
  | "needs_input" | "needs_approval" | "done" | "failed";

interface Finding {
  step: number;
  summary: string;
  sources: { id: string; uri: string }[];
  confidence: number;
}

interface RunView {
  runId: string;
  phase: RunPhase;
  goalInterpreted: string;
  step: number;
  estimatedSteps: number;
  currentLabel: string;
  findings: Finding[];          // partial value, always preserved
  pendingApproval: ApprovalRequest | null;
  degradedDisclosure: string | null;
  answerMarkdown: string | null;
  notCovered: string[];
  undoToken: string | null;
  lastSeq: number;
}

export function reduce(view: RunView, event: AgentEvent): RunView {
  // Out of order or duplicate delivery is normal on a reconnect.
  if (event.seq <= view.lastSeq) return view;
  const next = { ...view, lastSeq: event.seq };

  switch (event.type) {
    case "run.started":
      return { ...next, phase: "planning", runId: event.run_id,
               goalInterpreted: event.goal_interpreted,
               estimatedSteps: event.estimated_steps };

    case "plan.ready":
      // The plan is shown before execution specifically so a wrong
      // interpretation is corrected at step zero rather than at step six.
      return { ...next, phase: "planning" };

    case "step.started":
      return { ...next, phase: "working", step: event.step,
               estimatedSteps: event.of, currentLabel: event.label };

    case "step.finding":
      // Findings accumulate. If the run later fails, the user keeps these.
      return { ...next, findings: [...next.findings, toFinding(event)] };

    case "step.waiting":
      return { ...next, phase: "waiting",
               currentLabel: `Waiting for ${event.dependency}` };

    case "approval.required":
      return { ...next, phase: "needs_approval",
               pendingApproval: toApproval(event) };

    case "degraded":
      return { ...next, degradedDisclosure: event.disclosure };

    case "run.completed":
      return { ...next, phase: "done", answerMarkdown: event.answer_markdown,
               notCovered: event.not_covered, undoToken: event.undo_token,
               pendingApproval: null };

    case "run.failed":
      // Failure keeps the findings and offers a concrete next action, so the
      // user is never left with only an error string.
      return { ...next, phase: "failed", currentLabel: event.reason };

    default:
      return next;
  }
}
