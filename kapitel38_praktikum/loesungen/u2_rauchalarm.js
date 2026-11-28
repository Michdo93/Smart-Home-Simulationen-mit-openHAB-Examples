// Übung 2 (Musterlösung, gruppe1): Rauchalarm -- Licht an, Rollladen hoch
rules.JSRule({
  name: "U2: Rauchalarm",
  triggers: [triggers.ItemStateChangeTrigger("Gruppe1_Kue_Rauch_Alarm",
                                             undefined, "ON")],
  execute: () => {
    items.Gruppe1_Wz_Licht_Power.sendCommand("ON");
    items.Gruppe1_Flur_Licht_Power.sendCommand("ON");
    items.Gruppe1_Wz_Stehlampe_Helligkeit.sendCommand("100");
    items.Gruppe1_Wz_Rollladen_Position.sendCommand("UP");
  }
});
