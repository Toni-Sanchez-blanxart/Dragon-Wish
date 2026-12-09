package dragonwish.model

import kotlinx.serialization.Serializable

/** Skin del drac. El catàleg s'importa des de skins.csv i es converteix a skins.json. */
@Serializable
data class Skin(
    val id: Int,
    val nom: String,
    val descripcio: String,
    val preu: Int,
    val sprite: String
)
