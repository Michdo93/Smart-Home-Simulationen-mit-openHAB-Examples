// Kapitel 34: Rauchalarm in Groovy (JSR 223, ohne Hilfsbibliothek)
import org.openhab.core.automation.module.script.rulesupport.shared.simple.*
import org.openhab.core.config.core.Configuration
import java.time.LocalTime
import java.time.temporal.ChronoUnit

scriptExtension.importPreset("RuleSupport")
scriptExtension.importPreset("RuleSimple")

def regel = new SimpleRule() {
    Object execute(org.openhab.core.automation.Action module,
                   Map<String, ?> inputs) {
        events.sendCommand("MQ_Diele_Licht", "ON")
        def zeit = LocalTime.now().truncatedTo(ChronoUnit.SECONDS)
        events.postUpdate("RS_Meldung_Groovy", "Rauchalarm um " + zeit)
        return null
    }
}
regel.setName("Rauchalarm (Groovy)")
regel.setTriggers([
    TriggerBuilder.create()
        .withId("rauchalarm")
        .withTypeUID("core.ItemStateChangeTrigger")
        .withConfiguration(new Configuration(
            [itemName: "MQ_Kueche_Rauchalarm", state: "ON"]))
        .build()
])
automationManager.addRule(regel)
