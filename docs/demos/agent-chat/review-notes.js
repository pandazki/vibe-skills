window.reviewNotes = {
  title: "Agent Chat",
  featured: [
    {
      id: "composer",
      navLabel: "Attachment",
      title: "Keep the file visible and the draft compact",
      before: {
        src: "review-media/composer-before.webp",
        width: 780,
        height: 432,
        alt: "A message draft, the Rollout checklist PDF card, and the Attach and Send buttons occupy three rows. Ready to send appears twice.",
        caption: "The PDF occupies its own card, and Ready to send appears twice.",
        markup: {
          label: "A card for one file",
          strokes: [{ kind: "underline", from: [18.97, 49.28], to: [52.05, 49.28] }]
        }
      },
      after: {
        src: "review-media/composer-after.webp?v=relay2",
        width: 780,
        height: 226,
        alt: "The Rollout checklist.pdf chip sits above the draft. A paperclip starts the typing row and a dark Send arrow ends it.",
        caption: "The filename sits above the draft, with Attach and Send on the typing row.",
        markup: {
          label: "The filename is enough",
          strokes: [{ kind: "underline", from: [15.9, 35.84], to: [43.97, 35.84] }]
        }
      },
      strategy: "Use a filename chip for the attachment and put typing and sending on one row, leaving more room for the conversation."
    },
    {
      id: "handoff-edit",
      navLabel: "Handoff editing",
      title: "Edit the deadline in the handoff",
      before: {
        src: "review-media/handoff-edit-before.webp",
        width: 684,
        height: 530,
        alt: "The reply still gives Alex a Friday 10 AM deadline. A later user message asks to move it to Friday at 2 PM.",
        caption: "The correction is a new chat message; the earlier reply still says Friday at 10 AM.",
        markup: {
          label: "A correction in chat",
          strokes: [{ kind: "underline", from: [67.5, 91.3], to: [83.3, 91.3] }]
        }
      },
      after: {
        src: "review-media/handoff-edit-after.webp?v=relay2",
        width: 716,
        height: 408,
        alt: "A dark outline surrounds Fri 2 PM in Alex’s Due cell. Dashed lines mark the other editable fields.",
        caption: "Alex’s due cell now says Fri 2 PM, beside his name and decision.",
        markup: {
          label: "The corrected due cell",
          strokes: [{ kind: "underline", from: [71.65, 77.7], to: [85.47, 77.7] }]
        }
      },
      strategy: "Let readers correct the document itself so the revised deadline carries through to Copy and Download."
    },
    {
      id: "citation",
      navLabel: "Source citation",
      title: "Check the source beside the claim",
      before: {
        src: "review-media/citation-before.webp",
        width: 652,
        height: 292,
        alt: "The expanded Launch brief PDF card has a Page 4 label above the excerpt inside the card.",
        caption: "Opening the source card adds the full excerpt inside the reply.",
        markup: {
          label: "Excerpt inside the reply",
          strokes: [{ kind: "underline", from: [7.8, 84.9], to: [46.5, 84.9] }]
        }
      },
      after: {
        src: "review-media/citation-after.webp?v=relay2",
        width: 732,
        height: 302,
        alt: "The Launch brief page 4 link sits beside QA has signed off. The excerpt highlights “QA sign-off: complete.”",
        caption: "The page reference sits beside the QA claim, with its supporting words highlighted below.",
        markup: {
          label: "The words that confirm it",
          strokes: [{ kind: "underline", from: [7.24, 81.46], to: [46.17, 81.46] }]
        }
      },
      strategy: "Anchor the excerpt to its page reference and highlight the supporting words so readers can check the claim without losing their place."
    }
  ],
  more: [
    {
      id: "thread-header",
      navLabel: "Thread header",
      title: "Find the thread by its title",
      before: {
        src: "review-media/thread-header-before.webp",
        width: 780,
        height: 130,
        alt: "The mobile chat header shows Friday handoff above Relay assistant, with a purple Assistant online pill at the far right.",
        caption: "The title shares two lines with Relay assistant and an Assistant online badge.",
        markup: {
          label: "Repeated assistant identity",
          strokes: [{ kind: "underline", from: [14.9, 82.3], to: [36.2, 82.3] }]
        }
      },
      after: {
        src: "review-media/thread-header-after.webp?v=relay2",
        width: 780,
        height: 108,
        alt: "The mobile chat header shows the conversations menu and Friday handoff on a single line.",
        caption: "Friday handoff stands on one line beside the conversation switcher.",
        markup: {
          label: "The conversation title",
          strokes: [{ kind: "underline", from: [14.62, 66.67], to: [38.85, 66.67] }]
        }
      },
      strategy: "Give the conversation name and switcher the header, removing repeated assistant identity and the fixed online badge."
    },
    {
      id: "deadlines",
      navLabel: "Deadlines",
      title: "Scan the deadlines beside each decision",
      before: {
        src: "review-media/deadlines-before.webp",
        width: 680,
        height: 330,
        alt: "Two bullets say Priya must approve the release notes by Thursday at 3 PM and Alex must confirm the rollout window by Friday at 10 AM.",
        caption: "Each bullet leads with a topic and puts the deadline later in the sentence.",
        markup: {
          label: "Deadline inside a sentence",
          strokes: [{ kind: "underline", from: [29, 63.9], to: [52.5, 63.9] }]
        }
      },
      after: {
        src: "review-media/deadlines-after.webp?v=relay2",
        width: 732,
        height: 386,
        alt: "Thursday at 3 PM lines up with Approve release notes and Priya. Friday at 10 AM lines up with Confirm the rollout window and Alex.",
        caption: "The times align at the left; each decision and its owner share a row.",
        markup: {
          label: "Time has its own column",
          strokes: [{ kind: "underline", from: [2.87, 50.52], to: [15.71, 50.52] }]
        }
      },
      strategy: "Align times in a left column and keep each action with its owner, so readers can scan what is due and who must act."
    }
  ]
};
