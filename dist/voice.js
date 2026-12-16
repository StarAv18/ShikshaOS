function speech(host, notice) {
  let current = null,
    serial = 0;
  const synth = host.speechSynthesis;
  function stop() {
    serial++;
    const previous = current;
    current = null;
    try {
      previous?.abort();
    } catch {}
    synth?.cancel();
  }
  function read(text, locale) {
    stop();
    const voice = synth
      ?.getVoices()
      .find(
        (v) =>
          v.localService && v.lang.toLowerCase().startsWith(locale.slice(0, 2)),
      );
    if (!voice)
      return notice("No local voice for this language. Use the lesson text.");
    const line = new host.SpeechSynthesisUtterance(text);
    line.lang = locale;
    line.voice = voice;
    const turn = serial;
    line.onend = () => {
      if (turn === serial) notice("Finished reading.");
    };
    line.onerror = () => {
      if (turn === serial) notice("Playback unavailable. Use the lesson text.");
    };
    notice("Reading aloud…");
    synth.speak(line);
  }
  async function listen(locale, fill) {
    stop();
    const turn = serial,
      Engine = host.SpeechRecognition || host.webkitSpeechRecognition;
    try {
      if (!Engine?.available) throw Error();
      const mic = new Engine();
      if (!("processLocally" in mic)) throw Error();
      notice("Checking local speech support…");
      const state = await Engine.available({
        langs: [locale],
        processLocally: true,
      });
      if (turn !== serial) return;
      if (state !== "available") throw Error();
      mic.lang = locale;
      mic.processLocally = true;
      current = mic;
      mic.onresult = (e) => {
        if (turn === serial) {
          fill(e.results[0][0].transcript);
          notice("Edit your words before searching.");
          stop();
        }
      };
      mic.onerror = (e) => {
        if (turn === serial) {
          notice(
            e.error === "not-allowed"
              ? "Microphone permission denied. Type instead."
              : "Could not hear speech. Type or try again.",
          );
          stop();
        }
      };
      mic.onend = () => {
        if (turn === serial) {
          current = null;
          notice("Listening ended. Type or try again.");
        }
      };
      mic.start();
      notice("Listening… Speak one question.");
    } catch {
      if (turn === serial)
        notice(
          "Local speech recognition unavailable. Type your question instead.",
        );
    }
  }
  function finish() {
    if (!current) {
      stop();
      notice("Tap Speak to try again.");
      return;
    }
    try {
      current.stop();
    } catch {
      stop();
    }
  }
  return { stop, read, listen, finish };
}
if (typeof module !== "undefined") module.exports = speech;
