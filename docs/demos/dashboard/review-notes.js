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
        src: "review-media/next-incident-after.webp?v=overview3",
        width: 756,
        height: 630,
        alt: "A Resolved status sits beside Payments sync. Below it, Search indexing opens with Theo's name, three affected runs, its cause and actions.",
        caption: "Payments folds to its summary. Search indexing opens below with its cause and actions.",
        markup: {
          label: "Payments folds to its summary",
          strokes: [{ kind: "underline", from: [7.0106, 29.6825], to: [36.3757, 29.6825] }]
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
        src: "review-media/triage-after.webp?v=overview3",
        width: 756,
        height: 486,
        alt: "The open Payments sync row shows Mina, five failures, the payment-provider timeout, and Acknowledge and Resolve controls.",
        caption: "Read the cause of Mina’s incident, then acknowledge or resolve it on the same row.",
        markup: {
          label: "Resolve in the row",
          strokes: [{ kind: "underline", from: [43.1217, 86.0082], to: [55.6878, 86.0082] }]
        }
      },
      strategy: "Expand the incident with the most affected runs on arrival. Keep its cause, owner and controls together for the first decision."
    },
    {
      id: "headline-figures",
      title: "Keep the four headline figures together",
      before: {
        src: "review-media/headline-figures-before.webp",
        width: 756,
        height: 634,
        alt: "Four colored cards group 248 total runs, a 96.8 percent success rate, 8 failed runs and 2 open incidents.",
        caption: "The original already makes all four figures easy to compare in colored cards.",
        markup: {
          label: "Compare the same four figures",
          strokes: [
            { kind: "underline", from: [5.5556, 52.6814], to: [17.4603, 52.6814] },
            { kind: "underline", from: [54.8942, 52.6814], to: [74.6032, 52.6814] },
            { kind: "underline", from: [5.5556, 86.4353], to: [9.3915, 86.4353] },
            { kind: "underline", from: [54.8942, 86.2776], to: [58.4656, 86.2776] }
          ]
        }
      },
      after: {
        src: "review-media/headline-figures-after.webp?v=overview3",
        width: 756,
        height: 612,
        alt: "Four grouped figures show the same 248 total runs, 96.8 percent success rate, 8 failed runs and 2 open incidents, with period and live labels.",
        caption: "The same four figures stay together. Three describe the selected period; open incidents is a live count.",
        markup: {
          label: "Compare the same four figures",
          strokes: [
            { kind: "underline", from: [7.1429, 55.5556], to: [21.0317, 55.5556] },
            { kind: "underline", from: [55.4233, 55.5556], to: [77.7778, 55.5556] },
            { kind: "underline", from: [6.8783, 92.4837], to: [11.3757, 92.4837] },
            { kind: "underline", from: [55.5556, 92.3203], to: [59.6561, 92.3203] }
          ]
        }
      },
      strategy: "affectUI Metrics Dashboard keeps headline KPIs together for comparison. Preserve the original's clear group at the top and label Relay's period figures separately from live open incidents."
    }
  ],
  more: [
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
        src: "review-media/date-range-after.webp?v=overview3",
        width: 780,
        height: 180,
        alt: "The Operations dashboard header pairs its closed Last 30 days selector with Nov 1–30, 2026.",
        caption: "The same selection puts November 1–30 beside the closed filter.",
        markup: {
          label: "Print the actual dates",
          strokes: [{ kind: "underline", from: [4.359, 87.7778], to: [31.0256, 87.7778] }]
        }
      },
      strategy: "Keep the active interval in the header throughout the report. Show the dates under each option when the filter opens."
    },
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
        src: "review-media/failure-breakdown-after.webp?v=overview3",
        width: 628,
        height: 308,
        alt: "Two horizontal bars show five failed runs for Payments sync and three for Search indexing in the last seven days.",
        caption: "The same eight failures split into five for Payments sync and three for Search indexing.",
        markup: {
          label: "Name the workflow and its count",
          strokes: [{ kind: "underline", from: [8.4395, 86.039], to: [42.8344, 86.039] }]
        }
      },
      strategy: "Rank workflows by failed runs in the selected period. Print each count beside its name so a bar never has to carry the number alone."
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
        src: "review-media/daily-volume-after.webp?v=overview3",
        width: 756,
        height: 324,
        alt: "Seven daily bars are labeled 28, 34, 31, 40, 38, 34 and 43 for November 24 through 30.",
        caption: "Each of the seven bars carries its count. The final day stands out at 43 runs.",
        markup: {
          label: "Print the count here",
          strokes: [{ kind: "underline", from: [84.9206, 18.2099], to: [88.8889, 18.2099] }]
        }
      },
      strategy: "Use a separate bar for each day and print the count above it in the weekly view."
    }
  ]
};
