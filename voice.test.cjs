const test = require("node:test"),
  assert = require("node:assert/strict"),
  speech = require("./dist/voice.js");
test("voice fallback, denial, transcript, silence, interruption", async () => {
  let mic, msg, transcript, playing;
  class Engine {
    static async available() {
      return "available";
    }
    constructor() {
      mic = this;
      this.processLocally = false;
    }
    start() {
      assert(this.processLocally);
    }
    abort() {}
  }
  const host = {
    SpeechRecognition: Engine,
    SpeechSynthesisUtterance: class {},
    speechSynthesis: {
      getVoices: () => [{ localService: true, lang: "en-IN" }],
      speak: () => (playing = true),
      cancel: () => (playing = false),
    },
  };
  const v = speech(host, (s) => (msg = s)),
    run = () => v.listen("hi-IN", (t) => (transcript = t));
  await run();
  mic.onerror({ error: "not-allowed" });
  assert.match(msg, /denied/);
  await run();
  mic.onend();
  assert.match(msg, /ended/);
  await run();
  v.stop();
  mic.onresult({});
  assert.equal(transcript, undefined);
  await run();
  mic.onresult({ results: [[{ transcript: "वेग" }]] });
  assert.equal(transcript, "वेग");
  v.read("test", "en-IN");
  assert(playing);
  v.stop();
  assert(!playing);
  delete host.SpeechRecognition;
  await run();
  assert.match(msg, /unavailable/);
});
test("push-to-talk release finishes a live utterance", async () => {
  let finished = false;
  class Mic {
    static async available() {
      return "available";
    }
    constructor() {
      this.processLocally = false;
    }
    start() {}
    stop() {
      finished = true;
    }
    abort() {}
  }
  const v = speech({ SpeechRecognition: Mic }, () => {});
  await v.listen("en-IN", () => {});
  v.finish();
  assert(finished);
  v.stop();
});
