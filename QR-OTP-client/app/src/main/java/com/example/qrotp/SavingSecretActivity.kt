package com.example.qrotp

import android.annotation.SuppressLint
import android.os.Bundle
import android.view.View
import android.widget.Button
import android.widget.TextView
import android.widget.Toast
import androidx.activity.enableEdgeToEdge
import androidx.appcompat.app.AppCompatActivity

class SavingSecretActivity : AppCompatActivity() {
    private var uuidString: String? = null
    private var secretString: String? = null

    private lateinit var secretInfoTextView: TextView
    private lateinit var cancelButton: Button
    private lateinit var saveButton: Button


    @SuppressLint("SetTextI18n")
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        setContentView(R.layout.activity_saving_secret)


        secretInfoTextView = findViewById<TextView>(R.id.secretInfoTextView)
        cancelButton = findViewById<Button>(R.id.cancelButton)
        saveButton = findViewById<Button>(R.id.saveButton)


        if (intent.hasExtra("uuid") && intent.hasExtra("secret")) {
            uuidString = intent.getStringExtra("uuid")
            secretString = intent.getStringExtra("secret")
            secretInfoTextView.text = "uuid: $uuidString"

            saveButton.setOnClickListener {
                val sharedPreference = getSharedPreferences("secrets", MODE_PRIVATE)

                sharedPreference.edit().putString(uuidString, secretString).apply()

                Toast.makeText(this, "Saved", Toast.LENGTH_LONG).show()
                finish()

            }

            cancelButton.setOnClickListener {
                finish()
            }

        } else {
            secretInfoTextView.text = "Error"
            saveButton.visibility = View.INVISIBLE
            cancelButton.visibility = View.INVISIBLE
        }
    }
}