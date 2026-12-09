package dragonwish.model

import kotlinx.serialization.Serializable

/** Jugador amb les seves monedes i l'inventari de skins (es desa a usuari.json). */
@Serializable
data class Usuari(
    val nom: String,
    val monedes: Int = 0,
    val skinActivaId: Int = 1,
    val skinsComprades: List<Int> = listOf(1)
)
