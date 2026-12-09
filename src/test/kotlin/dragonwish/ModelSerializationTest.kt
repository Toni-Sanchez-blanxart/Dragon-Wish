package dragonwish

import dragonwish.model.Usuari
import kotlinx.serialization.encodeToString
import kotlinx.serialization.json.Json
import kotlin.test.Test
import kotlin.test.assertEquals

class ModelSerializationTest {
    @Test
    fun usuariSobreviuAJson() {
        val original = Usuari(nom = "toni", monedes = 40, skinActivaId = 2, skinsComprades = listOf(1, 2))
        val text = Json.encodeToString(original)
        val recuperat = Json.decodeFromString<Usuari>(text)
        assertEquals(original, recuperat)
    }
}
