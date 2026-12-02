window.reviewNotes = {
  title: "Dashboard",
  featured: [
    {
      id: "next-incident",
      title: "Fold the resolved incident back into the queue",
      before: {
        src: "review-media/next-incident-before.webp",
        width: 724,
        height: 730,
        alt: "After resolution, the Payments sync dialog stays open with a Resolved badge, two activity entries and a close button.",
        caption: "Payments stays open in its resolved dialog. Reaching Search indexing takes a close and another View.",
        markup: {
          label: "Payments fills the dialog",
          strokes: [{ kind: "underline", from: [8.15, 15.34], to: [49.03, 15.34] }]
        }
      },
      after: {
        src: "review-media/next-incident-after.webp?v=relay2",
        width: 756,
        height: 562,
        alt: "A check and the word Resolved sit beside Payments sync. Below it, Search indexing opens with a larger title, Theo’s name and three failed runs.",
        caption: "Payments takes one line once it’s resolved. Search indexing opens below with its cause and actions.",
        markup: {
          label: "Payments folds to one row",
          strokes: [{ kind: "underline", from: [3.84, 26.16], to: [30.03, 26.16] }]
        }
      },
      strategy: "Advance to the next open case after confirmation. Keep the finished row available for activity and undo."
    },
    {
      id: "triage",
      title: "Triage Payments from its queue row",
      before: {
        src: "review-media/triage-before.webp",
        width: 756,
        height: 378,
        alt: "A closed Payments sync row shows five affected runs, owner Mina, Open status and a View button.",
        caption: "Mina and five affected runs are visible. View opens a separate dialog for the cause and actions.",
        markup: {
          label: "Another dialog first",
          strokes: [{ kind: "underline", from: [84, 86.8], to: [91.4, 86.8] }]
        }
      },
      after: {
        src: "review-media/triage-after.webp?v=relay2",
        width: 756,
        height: 462,
        alt: "The open Payments sync row shows Mina, five failures, the payment-provider timeout, and Acknowledge and Resolve controls.",
        caption: "Read the cause of Mina’s incident, then acknowledge or resolve it on the same row.",
        markup: {
          label: "Resolve in the row",
          strokes: [{ kind: "underline", from: [35.85, 84.2], to: [48.02, 84.2] }]
        }
      },
      strategy: "Expand the incident with the most affected runs on arrival. Keep its cause, owner and controls together for the first decision."
    },
    {
      id: "date-range",
      title: "Show the selected period’s actual dates",
      before: {
        src: "review-media/date-range-before.webp",
        width: 780,
        height: 198,
        alt: "The Operations dashboard header shows a closed Last 30 days selector and the subtitle Monitor workflow runs and incidents.",
        caption: "After choosing 30 days, the header shows the relative period. Its dates are down in Run activity.",
        markup: {
          label: "Only a relative period",
          strokes: [{ kind: "underline", from: [71.3, 38.4], to: [90.5, 38.4] }]
        }
      },
      after: {
        src: "review-media/date-range-after.webp?v=relay2",
        width: 780,
        height: 206,
        alt: "The Operations dashboard header pairs its closed Last 30 days selector with Nov 1–30, 2026.",
        caption: "The same selection puts November 1–30 beside the closed filter.",
        markup: {
          label: "Print the actual dates",
          strokes: [{ kind: "underline", from: [4.74, 72.82], to: [28.08, 72.82] }]
        }
      },
      strategy: "Keep the active interval in the header throughout the report. Show the dates under each option when the filter opens."
    }
  ],
  more: [
    {
      id: "failure-breakdown",
      title: "Trace eight failures to two workflows",
      before: {
        src: "review-media/failure-breakdown-before.webp",
        width: 604,
        height: 570,
        alt: "A Run outcomes donut shows a 96.8 percent success rate. Its legend lists 240 successful runs and 8 failed runs.",
        caption: "The donut centers the 96.8% success rate. Its legend gives one total for failures.",
        markup: {
          label: "Eight, all lumped together",
          strokes: [{ kind: "underline", from: [64.6, 87.5], to: [79.3, 87.5] }]
        }
      },
      after: {
        src: "review-media/failure-breakdown-after.webp?v=relay2",
        width: 544,
        height: 504,
        alt: "Eight of 248 runs failed. Five solid cells correspond to Payments sync and three hatched cells to Search indexing. Each workflow has a printed count.",
        caption: "The three hatched cells match the Search indexing row. The five solid cells belong to Payments sync.",
        markup: {
          label: "Match the hatch to the workflow",
          strokes: [{ kind: "underline", from: [9.01, 93.65], to: [43.93, 93.65] }]
        }
      },
      strategy: "Give each failed run one cell. Repeat each fill pattern beside the workflow name and print its count."
    },
    {
      id: "daily-volume",
      title: "Label each day’s run count",
      before: {
        src: "review-media/daily-volume-before.webp",
        width: 712,
        height: 364,
        alt: "A smoothed line connects seven daily points against a vertical scale from zero to fifty, with four dates labeled.",
        caption: "The curve shows the weekly pattern. An exact count takes a lookup in Daily totals.",
        markup: {
          label: "Guess the last count",
          strokes: [{ kind: "arrow", from: [96.8, 11.5], to: [93.5, 17.9] }]
        }
      },
      after: {
        src: "review-media/daily-volume-after.webp?v=relay2",
        width: 756,
        height: 256,
        alt: "Seven daily bars are labeled 28, 34, 31, 40, 38, 34 and 43 for November 24 through 30.",
        caption: "Each of the seven bars carries its count. The final day stands out at 43 runs.",
        markup: {
          label: "Print the count here",
          strokes: [{ kind: "underline", from: [88.89, 17.58], to: [91.8, 17.58] }]
        }
      },
      strategy: "Use a separate bar for each day and print the count above it in the weekly view."
    }
  ]
};
