package dragonwish

import dragonwish.model.Config
import kotlinx.serialization.encodeToString
import kotlinx.serialization.json.Json

fun main() {
    val json = Json { prettyPrint = true; encodeDefaults = true }
    println("Dragon Wish - primera fase (fitxers)")
    println(json.encodeToString(Config()))
}
