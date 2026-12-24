const stationButtons = [...document.querySelectorAll('.stations button')]
const names = stationButtons.map(button => button.dataset.step)
const back = document.getElementById('back')
const next = document.getElementById('next')
const gate = document.querySelector('.gated')
const RELEASE = names.indexOf('release')
let current = 0
let approved = false

const showGate = () => {
  gate.classList.toggle('open', approved)
  const isBlocked = current === RELEASE && !approved
  const isLast = current === names.length - 1
  next.disabled = isBlocked
  next.textContent = isLast ? 'Start again' : `Next: ${stationButtons[current + 1].textContent}`
  if (isBlocked) next.textContent = 'Blocked until you approve'
  for (const button of stationButtons.slice(RELEASE + 1)) button.disabled = !approved
}

const showStep = index => {
  current = index
  stationButtons.forEach((button, position) => {
    button.setAttribute('aria-pressed', String(position === index))
    button.parentElement.classList.toggle('passed', position < index)
    document.getElementById(names[position]).hidden = position !== index
  })
  back.disabled = index === 0
  back.style.visibility = index === 0 ? 'hidden' : 'visible'
  showGate()
}

stationButtons.forEach((button, index) => button.addEventListener('click', () => showStep(index)))

const walkTo = index => {
  showStep(index)
  const heading = document.querySelector(`#${names[index]} h3`)
  heading.tabIndex = -1
  heading.focus({ preventScroll: true })
  document.querySelector('.stations').scrollIntoView({ block: 'start' })
}
back.addEventListener('click', () => walkTo(current - 1))
next.addEventListener('click', () => walkTo((current + 1) % names.length))

const offerChoice = (article, kind, onChoose) => {
  const buttons = article.querySelectorAll(`[data-${kind}]`)
  const choose = decision => {
    for (const button of buttons) {
      button.setAttribute('aria-pressed', String(button.dataset[kind] === decision))
    }
    for (const verdict of article.querySelectorAll('.verdict')) {
      verdict.hidden = verdict.dataset.when !== decision
    }
    onChoose(decision)
  }
  for (const button of buttons) button.addEventListener('click', () => choose(button.dataset[kind]))
  choose(buttons[0].dataset[kind])
}
offerChoice(document.getElementById('release'), 'review', decision => {
  approved = decision === 'approve'
  showGate()
})
offerChoice(document.getElementById('use'), 'partner', () => {})

for (const button of document.querySelectorAll('.copy')) {
  button.addEventListener('click', async () => {
    const code = document.getElementById(button.dataset.copy)
    try {
      await navigator.clipboard.writeText(code.textContent)
      button.textContent = 'Copied'
    } catch {
      getSelection().selectAllChildren(code)
      button.textContent = 'Selected'
    }
    setTimeout(() => { button.textContent = 'Copy' }, 2000)
  })
}

for (const control of document.querySelectorAll('.stations, .choices, .walk, .copy')) control.hidden = false
showStep(0)
