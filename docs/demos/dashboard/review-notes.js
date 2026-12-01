window.reviewNotes = {
  title: "Dashboard",
  featured: [
    {
      id: "next-incident",
      title: "Open the next incident after resolving one",
      before: {
        src: "review-media/next-incident-before.webp",
        width: 724,
        height: 730,
        alt: "After resolution, the Payments sync dialog stays open with a Resolved badge, two activity entries and a close button.",
        caption: "Payments stays open in its resolved dialog. Reaching Search indexing takes a close and another View.",
        markup: { target: [7.8, 9, 41.6, 7.4], label: "Still on Payments", anchor: [67, 11], shape: "underline" }
      },
      after: {
        src: "review-media/next-incident-after.webp",
        width: 756,
        height: 576,
        alt: "The queue shows one open incident. Payments is collapsed and marked Resolved. Search indexing is expanded with owner Theo and three failed runs.",
        caption: "Payments folds into a resolved row. Search indexing opens beneath it, with one incident left.",
        markup: { target: [18.2, 43, 31.1, 7.2], label: "Open Search next", anchor: [66, 44], shape: "underline" }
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
        markup: { target: [80.9, 75.2, 13.2, 15.3], label: "Another dialog first", anchor: [65, 81], shape: "oval" }
      },
      after: {
        src: "review-media/triage-after.webp",
        width: 756,
        height: 444,
        alt: "The open Payments sync row shows Mina, five failures, the payment-provider timeout, and Acknowledge and Resolve controls.",
        caption: "The first row opens with the provider timeout and both actions beside the incident.",
        markup: { target: [7.2, 70.7, 53.7, 20.7], label: "Act in the row", anchor: [65.8, 93.8], shape: "bracket" }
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
        markup: { target: [70.8, 21, 20.4, 14], label: "Only a relative period", anchor: [61, 10], shape: "underline" }
      },
      after: {
        src: "review-media/date-range-after.webp",
        width: 780,
        height: 186,
        alt: "The Operations dashboard header pairs its closed Last 30 days selector with Nov 1–30, 2026.",
        caption: "The same selection puts November 1–30 beside the closed filter.",
        markup: { target: [4.6, 62.6, 24.2, 13.2], label: "Print the actual dates", anchor: [45, 86], shape: "underline" }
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
        markup: { target: [58.6, 79.7, 22.8, 9.5], label: "Eight, all lumped together", anchor: [92, 74], shape: "oval" }
      },
      after: {
        src: "review-media/failure-breakdown-after.webp",
        width: 704,
        height: 646,
        alt: "A Failed runs panel shows 8 of 248 total runs, with five purple cells for Payments sync and three peach cells for Search indexing.",
        caption: "Five of the eight failures belong to Payments sync. The other three belong to Search indexing.",
        markup: { target: [85.7, 71.6, 6.3, 17.1], label: "Split eight by workflow", anchor: [75, 80], shape: "bracket" }
      },
      strategy: "Count each failed run once in the strip and label each workflow’s share. Keep the success rate with run activity below."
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
        markup: { target: [89.9, 14.3, 5.2, 9.7], label: "Guess the last count", anchor: [81, 4.8], shape: "oval" }
      },
      after: {
        src: "review-media/daily-volume-after.webp",
        width: 756,
        height: 240,
        alt: "Seven daily bars are labeled 28, 34, 31, 40, 38, 34 and 43 for November 24 through 30.",
        caption: "Each of the seven bars carries its count. The final day stands out at 43 runs.",
        markup: { target: [86.9, 4.5, 6.9, 15.7], label: "Print the count here", anchor: [72, 4.5], shape: "oval" }
      },
      strategy: "Use a separate bar for each day and print the count above it in the weekly view."
    }
  ]
};
