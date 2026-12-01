window.reviewNotes = {
  title: "Agent Chat",
  featured: [
    {
      id: "composer",
      title: "Remove the repeated “Ready to send”",
      before: {
        src: "review-media/composer-before.webp",
        width: 780,
        height: 432,
        alt: "A message draft, the Rollout checklist PDF card, and the Attach and Send buttons occupy three rows. Ready to send appears twice.",
        caption: "The queued PDF gets a card of its own. “Ready to send” appears on the card and below the composer.",
        markup: { target: [18.5, 49.4, 19.7, 7.5], echo: [3.3, 89.6, 20.3, 7.7], label: "Why say ready twice?", anchor: [46.5, 68], shape: "underline" }
      },
      after: {
        src: "review-media/composer-after.webp",
        width: 780,
        height: 226,
        alt: "A removable Rollout checklist PDF chip appears above one row containing the paperclip, the same message draft and the Send arrow.",
        caption: "The filename stays visible above a single row for attaching, typing and sending.",
        markup: { target: [8.7, 16.2, 44.8, 25], label: "Keep just the filename", anchor: [74, 18], shape: "bracket" }
      },
      strategy: "The file chip shows what will go out. Put Attach, the draft and Send on one line to free up space for the conversation."
    },
    {
      id: "handoff-edit",
      title: "Change a deadline in the handoff",
      before: {
        src: "review-media/handoff-edit-before.webp",
        width: 684,
        height: 530,
        alt: "The original reply gives Alex a 10 AM deadline. A later message from the user asks to move it to Friday at 2 PM.",
        caption: "The correction becomes another message. Friday at 10 AM is still in the original reply.",
        markup: { target: [67, 84.7, 17.4, 6.7], label: "Correction stuck in chat", anchor: [48, 73], shape: "underline" }
      },
      after: {
        src: "review-media/handoff-edit-after.webp",
        width: 716,
        height: 400,
        alt: "In the editable handoff table, the focused Due cell for Alex’s rollout decision reads Fri 2 PM.",
        caption: "Alex’s revised time occupies the Due cell beside his name and rollout decision.",
        markup: { target: [70.1, 68.4, 26.8, 13.6], label: "Edit the due cell", anchor: [92, 96], shape: "bracket" }
      },
      strategy: "Open the handoff from the reply and edit the field on the page. Copy and Download use that revised document."
    },
    {
      id: "citation",
      title: "Check the source without moving the reply",
      before: {
        src: "review-media/citation-before.webp",
        width: 652,
        height: 292,
        alt: "The expanded Launch brief PDF card has a Page 4 label above the excerpt inside the card.",
        caption: "Opening the PDF citation adds the excerpt to the body of the message.",
        markup: { target: [6.5, 46.6, 84, 37.9], label: "Quote stretches the reply", anchor: [97, 69], shape: "bracket" }
      },
      after: {
        src: "review-media/citation-after.webp",
        width: 744,
        height: 304,
        alt: "Beside QA has signed off, the Launch brief page 4 link opens a floating excerpt quoting both deadlines.",
        caption: "The page reference sits beside QA status and opens the same excerpt in a popover.",
        markup: { target: [18, 33.6, 78.6, 58.4], label: "Float the same quote", anchor: [7, 84], shape: "bracket" }
      },
      strategy: "Anchor the quote to its page reference so readers can verify the wording and return to the same spot."
    }
  ],
  more: [
    {
      id: "thread-header",
      title: "Let the thread title stand alone",
      before: {
        src: "review-media/thread-header-before.webp",
        width: 780,
        height: 130,
        alt: "The mobile chat header shows Friday handoff above Relay assistant, with a purple Assistant online pill at the far right.",
        caption: "The thread title shares the header with “Relay assistant” and a fixed “Assistant online” badge.",
        markup: { target: [14.2, 20.4, 31.5, 55.9], label: "Two lines for identity", anchor: [56, 61], shape: "bracket" }
      },
      after: {
        src: "review-media/thread-header-after.webp",
        width: 780,
        height: 108,
        alt: "The mobile chat header shows the conversations menu and Friday handoff on a single line.",
        caption: "Friday handoff names the thread in one line beside the conversations menu.",
        markup: { target: [14, 35.1, 25.6, 28], label: "Name the thread once", anchor: [61, 53], shape: "underline" }
      },
      strategy: "Reserve the header for orientation. Readers can see which conversation is open and where to switch."
    },
    {
      id: "deadlines",
      title: "Put the deadlines beside the decisions",
      before: {
        src: "review-media/deadlines-before.webp",
        width: 680,
        height: 330,
        alt: "Two bullets say Priya must approve the release notes by Thursday at 3 PM and Alex must confirm the rollout window by Friday at 10 AM.",
        caption: "Each bullet starts with the topic. You have to read to the end to find the deadline.",
        markup: { target: [28.5, 54.6, 24.9, 8.9], label: "Time buried in prose", anchor: [73, 59], shape: "underline" }
      },
      after: {
        src: "review-media/deadlines-after.webp",
        width: 732,
        height: 384,
        alt: "Thursday at 3 PM lines up with Approve release notes and Priya. Friday at 10 AM lines up with Confirm the rollout window and Alex.",
        caption: "Thursday and Friday share a column. Each time lines up with one action and its owner.",
        markup: { target: [1.7, 33.1, 12.9, 20.4], label: "Give time a column", anchor: [17.7, 22], shape: "bracket" }
      },
      strategy: "Give deadlines a fixed place at the left, start each action with a verb, and put the owner directly beneath it."
    }
  ]
};
