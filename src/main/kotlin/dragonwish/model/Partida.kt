package dragonwish.model

import kotlinx.serialization.Serializable

/** Resultat d'una partida acabada (es desa a partides.json). */
@Serializable
data class Partida(
    val id: Int,
    val usuari: String,
    val puntuacio: Int,
    val bolesMenjades: Int,
    val duradaSegons: Int,
    val data: String
)
