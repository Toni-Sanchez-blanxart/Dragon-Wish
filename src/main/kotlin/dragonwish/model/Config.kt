package dragonwish.model

import kotlinx.serialization.Serializable

/** Configuració del joc (es desa a config.json). Els valors per defecte s'usen si el fitxer no existeix. */
@Serializable
data class Config(
    val columnes: Int = 20,
    val files: Int = 20,
    val puntsPerBola: Int = 10,
    val puntsPerMoneda: Int = 10,
    val velocitatInicialMs: Int = 150
)
