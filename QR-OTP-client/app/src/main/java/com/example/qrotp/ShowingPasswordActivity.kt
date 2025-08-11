package com.example.qrotp

import android.os.Bundle
import android.util.Log
import android.widget.Button
import android.widget.TextView
import androidx.activity.enableEdgeToEdge
import androidx.appcompat.app.AppCompatActivity
import javax.crypto.Mac
import javax.crypto.spec.SecretKeySpec
import java.nio.ByteBuffer
import kotlin.experimental.and


class ShowingPasswordActivity : AppCompatActivity() {
    private var uuidString: String? = null
    private var verificationString: String? = null

    private lateinit var uuidTextView: TextView
    private lateinit var oneTimePasswordTextView: TextView
    private lateinit var doneButton: Button


    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        setContentView(R.layout.activity_showing_password)


        oneTimePasswordTextView = findViewById<TextView>(R.id.oneTimePasswordTextView)
        uuidTextView = findViewById<TextView>(R.id.uuidTextView)


        doneButton = findViewById<Button>(R.id.doneButton)
        doneButton.setOnClickListener { finish() }

        if (intent.hasExtra("uuid") && intent.hasExtra("verification")) {
            uuidString = intent.getStringExtra("uuid")
            verificationString = intent.getStringExtra("verification")


            val sharedPreference = getSharedPreferences("secrets", MODE_PRIVATE)
            if (sharedPreference.contains(uuidString)) {

                val secretByteArray = hexStringToByteArray(
                    sharedPreference.getString(uuidString, "").toString()
                )
                val seedByteArray = hexStringToByteArray(verificationString.toString())

                Log.d("123123", secretByteArray.size.toString())
                Log.d("123123", seedByteArray.toString())

                uuidTextView.text = uuidString

                oneTimePasswordTextView.text = getOtp(secretByteArray, seedByteArray).toString()


            }
        }
    }

    private fun hexStringToByteArray(hexString: String): ByteArray {
        val len = hexString.length
        val data = ByteArray(len / 2)
        for (i in 0 until len step 2) {
            data[i / 2] = Integer.parseInt(hexString.substring(i, i + 2), 16).toByte()
        }
        return data
    }

    private fun getOtp(secret: ByteArray, seed: ByteArray): Int {
        // Создаем HMAC-SHA1
        val mac = Mac.getInstance("HmacSHA1")
        val secretKeySpec = SecretKeySpec(secret, "HmacSHA1")
        mac.init(secretKeySpec)

        // Вычисляем HMAC-дайджест
        val hmacDigest = mac.doFinal(seed)

        // Определяем смещение
        val offset = (hmacDigest[hmacDigest.size - 1] and 0x0F).toInt()

        // Извлекаем 4 байта (31-битный код)
        val code = ByteBuffer.wrap(hmacDigest, offset, 4).int and 0x7FFFFFFF

        // Оставляем последние 6 цифр
        return code % 1_000_000
    }
}