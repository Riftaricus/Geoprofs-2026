import { useEffect, useState } from "react";
import { format, parseISO } from "date-fns";
import { nl } from "date-fns/locale/nl";
import { Check, X } from "lucide-react";

import {
  getReviewLeaves,
  reviewLeave,
  type LeaveReviewItem,
} from "../../api/leave/review";
import { DashboardLayout } from "../../components/layout/DashboardLayout";
import { Banner } from "../../components/ui/Banner";
import { Button } from "../../components/ui/Button";
import { PlanningCalendar } from "../planning/components/PlanningCalendar";

//backend types
const TYPE_LABELS: Record<string, string> = {
  holiday: "Vakantie",
  sick: "Ziek",
};

function formatDate(date: string) {
  return format(parseISO(date.slice(0, 10)), "d MMM yyyy", { locale: nl });
}

export function ReviewLeavePage() {
  const [leaves, setLeaves] = useState<LeaveReviewItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [busyId, setBusyId] = useState<number | null>(null);

  //de kalender springt naar de startdatum van de aangeklikte aanvraag
  const [selectedDate, setSelectedDate] = useState(
    format(new Date(), "yyyy-MM-dd"),
  );

  useEffect(() => {
    getReviewLeaves()
      .then(setLeaves)
      .catch(() => setError("Aanvragen konden niet worden geladen."))
      .finally(() => setLoading(false));
  }, []);

  //keurt een aanvraag goed of af en haalt hem daarna uit de lijst
  const handleReview = async (id: number, status: "accepted" | "rejected") => {
    setBusyId(id);
    setError(null);

    try {
      await reviewLeave(id, status);
      setLeaves((current) => current.filter((leave) => leave.id != id));
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Beoordelen is mislukt.",
      );
    } finally {
      setBusyId(null);
    }
  };

  return (
    <DashboardLayout role="manager">
      <div className="flex min-h-full flex-col gap-4">
        <h1 className="text-2xl font-semibold text-ink">Verlof beoordelen</h1>

        {error && <Banner variant="danger" title={error} />}

        <div className="grid min-h-0 grid-cols-1 gap-4 xl:grid-cols-[minmax(0,1fr)_300px]">
          <section className="rounded-xl border border-line bg-white shadow-sm">
            <div className="border-b border-line px-4 py-3">
              <h2 className="text-sm font-semibold text-geo-800">
                Openstaande aanvragen ({leaves.length})
              </h2>
            </div>

            {loading && (
              <p className="p-4 text-sm text-ink-muted">Aanvragen laden...</p>
            )}

            {!loading && leaves.length == 0 && (
              <p className="p-4 text-sm text-ink-muted">
                Er zijn geen aanvragen om te beoordelen.
              </p>
            )}

            <ul className="divide-y divide-line">
              {leaves.map((leave) => (
                <li
                  key={leave.id}
                  onClick={() => setSelectedDate(leave.start_date.slice(0, 10))}
                  className="flex cursor-pointer flex-col gap-3 p-4 hover:bg-surface-subtle sm:flex-row sm:items-center sm:justify-between"
                >
                  <div className="min-w-0">
                    <p className="text-sm font-semibold text-ink">
                      {leave.employee_name}
                    </p>

                    <p className="text-sm text-ink-muted">
                      {TYPE_LABELS[leave.leave_type] ?? leave.leave_type} ·{" "}
                      {formatDate(leave.start_date)} t/m{" "}
                      {formatDate(leave.end_date)} · {leave.workdays}{" "}
                      {leave.workdays == 1 ? "dag" : "dagen"}
                    </p>

                    {leave.comment && (
                      <p className="mt-1 text-xs text-ink-muted">
                        {leave.comment}
                      </p>
                    )}
                  </div>

                  <div
                    className="flex shrink-0 gap-2"
                    onClick={(event) => event.stopPropagation()}
                  >
                    <Button
                      variant="secondary"
                      icon={<X size={17} />}
                      disabled={busyId == leave.id}
                      onClick={() => handleReview(leave.id, "rejected")}
                    >
                      Afwijzen
                    </Button>

                    <Button
                      icon={<Check size={17} />}
                      disabled={busyId == leave.id}
                      onClick={() => handleReview(leave.id, "accepted")}
                    >
                      Goedkeuren
                    </Button>
                  </div>
                </li>
              ))}
            </ul>
          </section>

          <aside>
            <PlanningCalendar
              selectedDate={selectedDate}
              onChange={setSelectedDate}
            />
          </aside>
        </div>
      </div>
    </DashboardLayout>
  );
}
