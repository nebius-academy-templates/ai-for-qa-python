plugins {
    id("com.android.application") version "9.2.0" apply false
    id("org.jetbrains.kotlin.android") version "2.3.20" apply false
    id("org.jetbrains.kotlin.plugin.compose") version "2.3.20" apply false
    id("org.jetbrains.kotlin.jvm") version "2.3.20" apply false
    id("org.jetbrains.kotlin.plugin.serialization") version "2.3.20" apply false
    // Kotlin formatter/linter (the project's "ruff"). Plugin 14.2.0 supports
    // Gradle 9.x; the ktlint engine itself is pinned in the subprojects block.
    id("org.jlleitschuh.gradle.ktlint") version "14.2.0" apply false
}

val canonicalAgentSkills = layout.projectDirectory.dir(".agents/skills")
val claudeAgentSkills = layout.projectDirectory.dir(".claude/skills")
val canonicalSkillFiles =
    fileTree(canonicalAgentSkills) {
        include("*/SKILL.md")
    }

val syncAgentSkills by tasks.registering(Copy::class) {
    group = "agent skills"
    description = "Copies canonical agent SKILL.md files into the Claude skill mirror."
    from(canonicalAgentSkills) {
        include("*/SKILL.md")
    }
    into(claudeAgentSkills)
    includeEmptyDirs = false
}

tasks.register("checkAgentSkillsSync") {
    group = "verification"
    description = "Checks that every canonical agent SKILL.md has an identical Claude mirror."
    inputs.files(canonicalSkillFiles)
    inputs.dir(claudeAgentSkills)
    mustRunAfter(syncAgentSkills)

    doLast {
        val canonicalRoot = canonicalAgentSkills.asFile
        val claudeRoot = claudeAgentSkills.asFile
        val drift =
            canonicalSkillFiles.files
                .sortedBy { it.invariantSeparatorsPath }
                .mapNotNull { source ->
                    val relativePath = source.relativeTo(canonicalRoot)
                    val target = claudeRoot.resolve(relativePath.path)
                    when {
                        !target.isFile -> "missing mirror: ${target.relativeTo(projectDir)}"
                        !source.readBytes().contentEquals(target.readBytes()) ->
                            "out of sync: ${target.relativeTo(projectDir)}"
                        else -> null
                    }
                }

        check(drift.isEmpty()) {
            buildString {
                appendLine("Agent skills are not synchronized:")
                drift.forEach { appendLine("- $it") }
                append("Run: ./gradlew syncAgentSkills (or .\\gradlew.bat syncAgentSkills on Windows)")
            }
        }
        println("Agent skills are synchronized (${canonicalSkillFiles.files.size} checked).")
    }
}

// Apply ktlint to both modules from one place. Engine 1.8.0 parses the
// project's Kotlin (2.3.20) sources; style knobs live in /.editorconfig.
subprojects {
    apply(plugin = "org.jlleitschuh.gradle.ktlint")
    configure<org.jlleitschuh.gradle.ktlint.KtlintExtension> {
        version.set("1.8.0")
    }
}
