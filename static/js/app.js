const form = document.getElementById("upload-form");
const fileInput = document.getElementById("file-input");
const previewImg = document.getElementById("preview-img");

const resultBlock = document.getElementById("result");
const resultLabel = document.getElementById("result-label");
const resultConfidence = document.getElementById("result-confidence");
const resultTime = document.getElementById("result-time");
const resultExtra = document.getElementById("result-extra");

const errorBlock = document.getElementById("error");

// предпросмотр изображения
fileInput.addEventListener("change", () => {
	const file = fileInput.files[0];
	if (!file) return;

	const reader = new FileReader();
	reader.onload = e => {
		previewImg.src = e.target.result;
		previewImg.style.display = "block";
	};
	reader.readAsDataURL(file);
});

// отправка формы
form.addEventListener("submit", async (event) => {
	event.preventDefault();
	errorBlock.classList.add("hidden");
	resultBlock.classList.add("hidden");

	const file = fileInput.files[0];
	if (!file) {
		showError("Пожалуйста, выберите файл.");
		return;
	}

	const formData = new FormData();
	formData.append("file", file);

	try {
		const response = await fetch("/api/images/process", {
			method: "POST",
			body: formData,
		});

		if (!response.ok) {
			const err = await response.json().catch(() => ({}));
			const msg = err.detail || `Ошибка сервера: ${response.status}`;
			showError(msg);
			return;
		}

		const data = await response.json();

		resultLabel.textContent = data.label ?? "—";
		resultConfidence.textContent = data.confidence != null
			? (data.confidence * 100).toFixed(1) + " %"
			: "—";
		resultTime.textContent = data.processing_time_ms?.toFixed
			? data.processing_time_ms.toFixed(1)
			: data.processing_time_ms ?? "—";
		resultExtra.textContent = data.extra_info
			? JSON.stringify(data.extra_info, null, 2)
			: "";

		resultBlock.classList.remove("hidden");
	} catch (err) {
		console.error(err);
		showError("Не удалось отправить запрос. Проверьте соединение с сервером.");
	}
});

function showError(message) {
	errorBlock.textContent = message;
	errorBlock.classList.remove("hidden");
}
