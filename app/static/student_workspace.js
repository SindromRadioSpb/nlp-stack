const progressButtons = document.querySelectorAll("[data-progress-button]");
const srsReviewButtons = document.querySelectorAll("[data-srs-review-button]");

for (const button of progressButtons) {
  button.addEventListener("click", async () => {
    const learnerId = button.dataset.learnerId;
    const packageId = button.dataset.packageId;
    const textUnitId = button.dataset.textUnitId;
    const unitOrder = Number(button.dataset.unitOrder || "1");
    const totalUnits = Number(button.dataset.totalUnits || "1");
    const nextAction = button.dataset.nextAction || "continue_reading";

    const completionPercent = Math.min(
      100,
      Math.round((unitOrder / Math.max(totalUnits, 1)) * 100),
    );
    const originalLabel = button.textContent;
    button.disabled = true;
    button.textContent = "Saving checkpoint...";

    try {
      const response = await fetch(`/api/v1/readings/${packageId}/progress`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-Actor-Id": learnerId,
        },
        body: JSON.stringify({
          learner_id: learnerId,
          completion_percent: completionPercent,
          current_text_unit_id: textUnitId,
          next_recommended_action: nextAction,
        }),
      });

      if (!response.ok) {
        const payload = await response.json().catch(() => ({
          detail: "Progress update failed.",
        }));
        throw new Error(payload.detail || "Progress update failed.");
      }

      const nextUrl = new URL(window.location.href);
      nextUrl.searchParams.set("unit_id", textUnitId);
      nextUrl.searchParams.set("notice", "Checkpoint saved through reading API.");
      window.location.assign(nextUrl.toString());
    } catch (error) {
      const message =
        error instanceof Error ? error.message : "Progress update failed.";
      button.disabled = false;
      button.textContent = originalLabel;
      window.alert(message);
    }
  });
}

for (const button of srsReviewButtons) {
  button.addEventListener("click", async () => {
    const learnerId = button.dataset.learnerId;
    const cardId = button.dataset.cardId;
    const outcome = button.dataset.outcome || "good";
    const originalLabel = button.textContent;
    button.disabled = true;
    button.textContent = "Saving review...";

    try {
      const response = await fetch(`/api/v1/readings/srs/${cardId}/review`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-Actor-Id": learnerId,
        },
        body: JSON.stringify({
          learner_id: learnerId,
          outcome,
        }),
      });

      if (!response.ok) {
        const payload = await response.json().catch(() => ({
          detail: "SRS review failed.",
        }));
        throw new Error(payload.detail || "SRS review failed.");
      }

      const nextUrl = new URL(window.location.href);
      nextUrl.searchParams.set("notice", "SRS review saved.");
      window.location.assign(nextUrl.toString());
    } catch (error) {
      const message =
        error instanceof Error ? error.message : "SRS review failed.";
      button.disabled = false;
      button.textContent = originalLabel;
      window.alert(message);
    }
  });
}
