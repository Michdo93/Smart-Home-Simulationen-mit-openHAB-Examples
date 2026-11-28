// Kapitel 34: Rauchalarm in JavaScript (JS Scripting, openhab-js)
rules.JSRule({
  name: "Rauchalarm (JavaScript)",
  triggers: [triggers.ItemStateChangeTrigger("MQ_Kueche_Rauchalarm",
                                             undefined, "ON")],
  execute: (event) => {
    items.MQ_Diele_Licht.sendCommand("ON");
    const zeit = time.LocalTime.now().withNano(0);
    items.RS_Meldung_JS.postUpdate("Rauchalarm um " + zeit);
  }
});
